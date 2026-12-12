"""
Outbound Campaign Orchestration Engine.
Coordinates lead ingestion, sector matching, cadence generation,
rate-limiting, opt-out validation, and SMTP / dry-run dispatch.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd

from .cadence import render_touch
from .matcher import SectorMatcher
from .smtp import SMTPEngine
from .tracker import CampaignTracker


class OutboundEngine:
    """Main orchestrator for PWAS benchmark-matched outbound campaigns."""

    def __init__(
        self,
        leads_csv_path: Optional[Path] = None,
        db_path: Optional[Path] = None,
        smtp_engine: Optional[SMTPEngine] = None,
        daily_limit: int = 15,
    ):
        self.root_dir = Path(__file__).resolve().parent.parent
        self.leads_csv_path = leads_csv_path or (self.root_dir / "data" / "leads_pnw_compliance.csv")
        if not self.leads_csv_path.exists():
            alt_path = self.root_dir / "leads_pnw_compliance.csv"
            if alt_path.exists():
                self.leads_csv_path = alt_path

        self.matcher = SectorMatcher(self.root_dir)
        self.tracker = CampaignTracker(db_path=db_path, default_daily_limit=daily_limit)
        self.smtp = smtp_engine or SMTPEngine()
        self._leads_df = None

    def load_leads(self) -> pd.DataFrame:
        if self._leads_df is None:
            if not self.leads_csv_path.exists():
                raise FileNotFoundError(f"Leads database not found at {self.leads_csv_path}")
            self._leads_df = pd.read_csv(self.leads_csv_path).fillna("")
        return self._leads_df

    def get_lead(self, identifier: Any) -> Optional[Dict[str, Any]]:
        """Look up lead by integer index or company name."""
        df = self.load_leads()
        if isinstance(identifier, int):
            if 0 <= identifier < len(df):
                return df.iloc[identifier].to_dict()
            return None
        
        # Search by company name
        matches = df[df["company_name"].str.lower().str.contains(str(identifier).lower())]
        if not matches.empty:
            return matches.iloc[0].to_dict()
        return None

    def preview_lead_email(self, lead_identifier: Any, touch: int = 1) -> Dict[str, Any]:
        """
        Renders complete preview of outbound email and attached PDF
        without performing any dispatch or rate consumption.
        """
        lead = self.get_lead(lead_identifier)
        if not lead:
            raise ValueError(f"Lead '{lead_identifier}' not found in database.")

        match = self.matcher.match_lead(lead)
        rendered = render_touch(touch=touch, lead=lead, match=match)

        # Synthesize recipient email if not explicitly in CSV
        persona_name = str(lead.get("compliance_persona_name", "compliance")).lower().replace(" ", ".")
        company_domain = "".join(c for c in lead.get("company_name", "company").lower() if c.isalnum()) + ".com"
        email_addr = f"{persona_name}@{company_domain}"

        is_opted_out = self.tracker.is_opted_out(email_addr, lead.get("company_name"))

        return {
            "lead": lead,
            "recipient_email": email_addr,
            "benchmark_match": match,
            "touch_details": rendered,
            "is_opted_out": is_opted_out,
        }

    def dispatch_batch(
        self,
        touch: int = 1,
        limit: Optional[int] = None,
        dry_run: bool = True,
        category_filter: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Processes batch outbound dispatch up to daily limit or specified count.
        Enforces domain-safety rate limiting and skips opted-out leads.
        """
        df = self.load_leads()
        if category_filter and category_filter != "ALL":
            cat_lower = category_filter.lower()
            df = df[df["category"].str.lower().str.contains(cat_lower)]

        results = []
        batch_limit = limit or self.tracker.get_daily_limit()

        for idx, row in df.iterrows():
            if len(results) >= batch_limit:
                break

            lead = row.to_dict()
            comp_name = str(lead.get("company_name", f"Company_{idx}"))
            persona_name = str(lead.get("compliance_persona_name", "compliance")).lower().replace(" ", ".")
            company_domain = "".join(c for c in comp_name.lower() if c.isalnum()) + ".com"
            email_addr = f"{persona_name}@{company_domain}"

            # Check opt out
            if self.tracker.is_opted_out(email_addr, comp_name):
                continue

            # Check rate limit unless in dry-run mode
            if not dry_run:
                can_send, reason = self.tracker.can_dispatch()
                if not can_send:
                    results.append({
                        "lead_index": idx,
                        "company_name": comp_name,
                        "recipient": email_addr,
                        "status": "THROTTLED",
                        "reason": reason,
                    })
                    break

            # Match sector & render
            match = self.matcher.match_lead(lead)
            rendered = render_touch(touch=touch, lead=lead, match=match)

            # Send or dry-run
            res = self.smtp.send(
                recipient_email=email_addr,
                subject=rendered["subject"],
                text_body=rendered["text_body"],
                html_body=rendered["html_body"],
                attachment_path=rendered["attachment_path"],
                attachment_name=rendered["attachment_name"],
                dry_run=dry_run,
            )

            # Record dispatch if real send or simulated
            if not dry_run and res["status"] in ("SENT", "SIMULATED", "ERROR"):
                self.tracker.record_dispatch(
                    lead_id=str(idx),
                    company_name=comp_name,
                    recipient_email=email_addr,
                    touch=touch,
                    benchmark_id=match["benchmark_id"],
                    subject=rendered["subject"],
                    status=res["status"],
                    error_message=res.get("error", ""),
                )
            elif dry_run:
                # Log to tracker with DRY_RUN status for tracking
                self.tracker.record_dispatch(
                    lead_id=str(idx),
                    company_name=comp_name,
                    recipient_email=email_addr,
                    touch=touch,
                    benchmark_id=match["benchmark_id"],
                    subject=rendered["subject"],
                    status="DRY_RUN",
                )

            res["lead_index"] = idx
            res["company_name"] = comp_name
            res["touch"] = touch
            res["benchmark"] = match["benchmark_id"]
            results.append(res)

        return results
