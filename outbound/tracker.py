"""
Campaign State Tracker & Rate Limiter for Outbound Dispatch Engine.
Stores opt-outs, dispatches, and enforces configurable daily domain rate limits
in an ACID-compliant local SQLite database.
"""

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class CampaignTracker:
    """Manages dispatch records, opt-outs, and throttled daily rate limits."""

    def __init__(self, db_path: Optional[Path] = None, default_daily_limit: int = 15):
        if db_path is None:
            root_dir = Path(__file__).resolve().parent.parent
            self.db_path = root_dir / "data" / "outbound_campaign.db"
        else:
            self.db_path = Path(db_path)
        
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.default_daily_limit = default_daily_limit
        self._init_db()

    @contextmanager
    def _get_conn(self):
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def _init_db(self):
        with self._get_conn() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS opt_outs (
                    email TEXT PRIMARY KEY,
                    company_name TEXT,
                    opted_out_at TEXT,
                    reason TEXT
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS dispatches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lead_id TEXT,
                    company_name TEXT,
                    recipient_email TEXT,
                    touch INTEGER,
                    benchmark_id TEXT,
                    subject TEXT,
                    sent_at TEXT,
                    status TEXT,
                    error_message TEXT
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS campaign_config (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
            """)
            conn.commit()

    def get_daily_limit(self) -> int:
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT value FROM campaign_config WHERE key = 'daily_limit'")
            row = cur.fetchone()
            if row:
                return int(row["value"])
        return self.default_daily_limit

    def set_daily_limit(self, limit: int):
        with self._get_conn() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO campaign_config (key, value) VALUES ('daily_limit', ?)",
                (str(limit),)
            )
            conn.commit()

    def get_sent_count_last_24h(self) -> int:
        cutoff = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT COUNT(*) as cnt FROM dispatches WHERE sent_at >= ? AND status = 'SENT'",
                (cutoff,)
            )
            row = cur.fetchone()
            return int(row["cnt"]) if row else 0

    def can_dispatch(self) -> Tuple[bool, str]:
        """Check if rate limit allows dispatching another email."""
        limit = self.get_daily_limit()
        sent = self.get_sent_count_last_24h()
        if sent >= limit:
            return False, f"Daily limit reached: {sent}/{limit} sent in the last 24h. Throttling for domain safety."
        return True, f"Rate limit OK: {sent}/{limit} sent in the last 24h."

    def is_opted_out(self, email: str, company_name: Optional[str] = None) -> bool:
        """Check if email or company is opted out."""
        email_clean = email.strip().lower()
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT 1 FROM opt_outs WHERE lower(email) = ?", (email_clean,))
            if cur.fetchone():
                return True
            if company_name:
                comp_clean = company_name.strip().lower()
                cur.execute("SELECT 1 FROM opt_outs WHERE lower(company_name) = ?", (comp_clean,))
                if cur.fetchone():
                    return True
        return False

    def record_opt_out(self, email: str, company_name: str = "", reason: str = "User request"):
        """Record an opt-out."""
        with self._get_conn() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO opt_outs (email, company_name, opted_out_at, reason) VALUES (?, ?, ?, ?)",
                (email.strip().lower(), company_name.strip(), datetime.now(timezone.utc).isoformat(), reason),
            )
            conn.commit()

    def list_opt_outs(self) -> List[Dict[str, Any]]:
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM opt_outs ORDER BY opted_out_at DESC")
            return [dict(r) for r in cur.fetchall()]

    def record_dispatch(
        self,
        lead_id: str,
        company_name: str,
        recipient_email: str,
        touch: int,
        benchmark_id: str,
        subject: str,
        status: str = "SENT",
        error_message: str = "",
    ) -> int:
        """Log a dispatch event."""
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO dispatches 
                (lead_id, company_name, recipient_email, touch, benchmark_id, subject, sent_at, status, error_message)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    lead_id,
                    company_name,
                    recipient_email,
                    touch,
                    benchmark_id,
                    subject,
                    datetime.now(timezone.utc).isoformat(),
                    status,
                    error_message,
                ),
            )
            conn.commit()
            return cur.lastrowid

    def get_lead_dispatch_history(self, lead_id: str) -> List[Dict[str, Any]]:
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM dispatches WHERE lead_id = ? ORDER BY sent_at ASC", (lead_id,))
            return [dict(r) for r in cur.fetchall()]

    def get_campaign_stats(self) -> Dict[str, Any]:
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) as total FROM dispatches WHERE status = 'SENT'")
            total_sent = cur.fetchone()["total"]
            cur.execute("SELECT COUNT(DISTINCT recipient_email) as leads_touched FROM dispatches WHERE status = 'SENT'")
            leads_touched = cur.fetchone()["leads_touched"]
            cur.execute("SELECT COUNT(*) as opt_outs FROM opt_outs")
            total_opt_outs = cur.fetchone()["opt_outs"]
            
            by_touch = {}
            for t in (1, 2, 3):
                cur.execute("SELECT COUNT(*) as cnt FROM dispatches WHERE touch = ? AND status = 'SENT'", (t,))
                by_touch[f"touch_{t}"] = cur.fetchone()["cnt"]

        return {
            "total_sent": total_sent,
            "leads_touched": leads_touched,
            "total_opt_outs": total_opt_outs,
            "by_touch": by_touch,
            "daily_sent_24h": self.get_sent_count_last_24h(),
            "daily_limit": self.get_daily_limit(),
        }
