"""
Interactive Command-Line Interface for PWAS Outbound Dispatch Engine.
Features:
- Interactive dry-run preview mode (inspect rendered email + attached PDF without sending)
- Throttled batch dispatch with configurable domain safety rate-limiting (default: 15/day)
- Campaign health and opt-out tracking management.
"""

import argparse
import sys
from pathlib import Path
from pprint import pprint

from .engine import OutboundEngine
from .smtp import SMTPEngine
from .tracker import CampaignTracker


def main():
    parser = argparse.ArgumentParser(
        description="PWAS Outbound Commercial Dispatch Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", help="Subcommand to execute")

    # Command: preview
    prev_parser = subparsers.add_parser("preview", help="Preview rendered email and PDF attachment for a lead")
    prev_parser.add_argument("--lead", "-l", default="0", help="Lead index (e.g. 0) or company name substring")
    prev_parser.add_argument("--touch", "-t", type=int, default=1, choices=[1, 2, 3], help="Cadence touch step (1, 2, or 3)")

    # Command: dry-run
    dry_parser = subparsers.add_parser("dry-run", help="Simulate batch campaign dispatch with zero network calls")
    dry_parser.add_argument("--touch", "-t", type=int, default=1, choices=[1, 2, 3], help="Cadence touch step")
    dry_parser.add_argument("--limit", "-n", type=int, default=15, help="Maximum emails to simulate (default 15)")
    dry_parser.add_argument("--category", "-c", default=None, help="Filter by sector category substring")

    # Command: dispatch
    disp_parser = subparsers.add_parser("dispatch", help="Execute live throttled batch dispatch via configured SMTP")
    disp_parser.add_argument("--touch", "-t", type=int, default=1, choices=[1, 2, 3], help="Cadence touch step")
    disp_parser.add_argument("--limit", "-n", type=int, default=15, help="Batch limit (default 15/day for safety)")
    disp_parser.add_argument("--category", "-c", default=None, help="Filter by sector category substring")

    # Command: status
    subparsers.add_parser("status", help="View campaign stats, rate-limiting status, and opt-outs")

    # Command: opt-out
    opt_parser = subparsers.add_parser("opt-out", help="Manage campaign opt-outs")
    opt_parser.add_argument("--email", "-e", help="Record an email opt-out")
    opt_parser.add_argument("--company", help="Company name associated with opt-out")
    opt_parser.add_argument("--list", action="store_true", help="List all registered opt-outs")

    # Command: set-limit
    limit_parser = subparsers.add_parser("set-limit", help="Configure daily dispatch throttle quota")
    limit_parser.add_argument("limit", type=int, help="Daily email limit (e.g. 15)")

    args = parser.parse_args()

    engine = OutboundEngine()

    if args.command == "preview":
        lead_id = int(args.lead) if args.lead.isdigit() else args.lead
        try:
            prev = engine.preview_lead_email(lead_id, touch=args.touch)
        except Exception as e:
            print(f"[!] Error generating preview: {e}")
            sys.exit(1)

        lead = prev["lead"]
        bench = prev["benchmark_match"]
        touch = prev["touch_details"]

        print("=" * 70)
        print(f"OUTBOUND DISPATCH PREVIEW - TOUCH {touch['touch']} ({touch['touch_name']})")
        print("=" * 70)
        print(f"Company:           {lead.get('company_name')}")
        print(f"Contact Persona:   {lead.get('compliance_persona_name')} ({lead.get('compliance_persona_title')})")
        print(f"Facility Location: {lead.get('facility_city')}, {lead.get('facility_state')}")
        print(f"Recipient Email:   {prev['recipient_email']}")
        print(f"Opted-out Status:  {'YES - SUPPRESSED' if prev['is_opted_out'] else 'NO - ACTIVE'}")
        print("-" * 70)
        print(f"Benchmark Match:   {bench['benchmark_id']}")
        print(f"Benchmark Title:   {bench['benchmark_title']}")
        print(f"Sector Category:   {bench['sector_label']}")
        print(f"PDF Deliverable:   {bench['pdf_path'].name} ({bench['pdf_size_bytes']:,} bytes)")
        print(f"Attachment Valid:  {'EXISTS & VERIFIED' if bench['pdf_exists'] else 'MISSING'}")
        print("-" * 70)
        print(f"SUBJECT: {touch['subject']}")
        print("-" * 70)
        print("EMAIL BODY TEXT (PREVIEW):")
        print(touch["text_body"])
        print("=" * 70)

    elif args.command == "dry-run":
        print(f"[*] Executing DRY-RUN campaign batch for Touch {args.touch} (Limit: {args.limit})...")
        results = engine.dispatch_batch(touch=args.touch, limit=args.limit, dry_run=True, category_filter=args.category)
        print(f"[+] Dry-run simulation completed for {len(results)} leads:\n")
        for r in results:
            att = r.get("attachment")
            att_info = f" | Attached: {att['name']} ({att['size_bytes']:,} B)" if att and att.get("exists") else ""
            print(f"  [{r['status']}] Lead #{r['lead_index']}: {r['company_name']} -> {r['recipient']} | Bench: {r['benchmark']}{att_info}")
        print(f"\n[+] Total Simulated Dispatches: {len(results)}. Zero network packets transmitted.")

    elif args.command == "dispatch":
        can_send, reason = engine.tracker.can_dispatch()
        print(f"[*] Rate Limit Status: {reason}")
        if not can_send:
            print("[!] Halting dispatch to maintain domain safety.")
            sys.exit(1)

        print(f"[*] Starting throttled live dispatch for Touch {args.touch} (Limit: {args.limit})...")
        results = engine.dispatch_batch(touch=args.touch, limit=args.limit, dry_run=False, category_filter=args.category)
        print(f"\n[+] Dispatched {len(results)} messages:")
        for r in results:
            print(f"  [{r['status']}] {r['company_name']} -> {r['recipient']} (Touch {r.get('touch')})")

    elif args.command == "status":
        stats = engine.tracker.get_campaign_stats()
        print("=" * 60)
        print("PWAS OUTBOUND CAMPAIGN STATUS & REVENUE EXECUTION METRICS")
        print("=" * 60)
        print(f"Total Dispatches Logged:  {stats['total_sent']}")
        print(f"Unique Leads Reached:     {stats['leads_touched']}")
        print(f"Total Opt-Outs Enforced:  {stats['total_opt_outs']}")
        print(f"Sent in Last 24 Hours:    {stats['daily_sent_24h']} / {stats['daily_limit']} allowed")
        print(f"Rate Limiting Status:     {'SAFE / WITHIN QUOTA' if stats['daily_sent_24h'] < stats['daily_limit'] else 'AT CAPACITY'}")
        print("\nCadence Progress:")
        print(f"  - Touch 1 (Ecology Pub #24-04-015 Briefing):  {stats['by_touch']['touch_1']}")
        print(f"  - Touch 2 (SFI Chase Reduction Memo):        {stats['by_touch']['touch_2']}")
        print(f"  - Touch 3 (Free Sample Audit on 25 Parts):   {stats['by_touch']['touch_3']}")
        print("=" * 60)

    elif args.command == "opt-out":
        if args.list:
            opts = engine.tracker.list_opt_outs()
            print(f"[*] Registered Opt-Outs ({len(opts)}):")
            for o in opts:
                print(f"  - {o['email']} ({o.get('company_name', 'N/A')}) - Opted out at {o['opted_out_at']}")
        elif args.email:
            engine.tracker.record_opt_out(email=args.email, company_name=args.company or "")
            print(f"[+] Successfully recorded opt-out for {args.email}. Future dispatches suppressed.")
        else:
            opt_parser.print_help()

    elif args.command == "set-limit":
        engine.tracker.set_daily_limit(args.limit)
        print(f"[+] Daily domain throttle quota updated to {args.limit} emails/day.")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
