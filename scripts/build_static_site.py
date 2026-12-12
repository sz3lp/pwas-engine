"""
Static Distribution Bundle Generator for FedShredder (fedshredder.com).
Compiles all 6 standalone client-facing web templates into a static, 
zero-dependency production distribution bundle in PWAS/dist/ and synchronizes 
with Gov Proposal/govproposal-ai/dist for 1-click cloud deployment.
"""

import os
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = BASE_DIR / "templates"
DIST_DIR = BASE_DIR / "dist"
GOV_PROPOSAL_DIST = Path(r"C:\Users\lukep\Gov Proposal\govproposal-ai\dist")

PAGES = [
    ("home.html", "index.html", ""),
    ("bom_workspace.html", "bom.html", "bom"),
    ("rfp_workspace.html", "rfp.html", "rfp"),
    ("intake_portal.html", "intake.html", "intake"),
    ("directory_archive.html", "directory.html", "directory"),
    ("pricing_calculator.html", "pricing.html", "pricing"),
]

def build_static_bundle():
    print(f"[*] Building static distribution bundle in: {DIST_DIR}")
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Copy & generate all pages
    for template_name, flat_filename, route_slug in PAGES:
        src_file = TEMPLATES_DIR / template_name
        if not src_file.exists():
            print(f"[!] Warning: Template {template_name} not found at {src_file}")
            continue

        content = src_file.read_text(encoding="utf-8")

        # Flat file (e.g. dist/pricing.html or dist/index.html)
        flat_dest = DIST_DIR / flat_filename
        flat_dest.write_text(content, encoding="utf-8")
        print(f"  [+] Wrote flat page: {flat_dest.name} ({len(content):,} bytes)")

        # Directory index (e.g. dist/pricing/index.html)
        if route_slug:
            slug_dir = DIST_DIR / route_slug
            slug_dir.mkdir(parents=True, exist_ok=True)
            index_dest = slug_dir / "index.html"
            index_dest.write_text(content, encoding="utf-8")
            print(f"  [+] Wrote directory index: {route_slug}/index.html")

    # 2. Copy static assets if present
    assets_dir = BASE_DIR / "pfas_bom" / "assets"
    if assets_dir.exists():
        dist_assets = DIST_DIR / "assets"
        shutil.copytree(assets_dir, dist_assets, dirs_exist_ok=True)
        print(f"  [+] Synced static assets to {dist_assets}")

    # 3. Synchronize to Gov Proposal distribution directory if present
    if GOV_PROPOSAL_DIST.parent.exists():
        GOV_PROPOSAL_DIST.mkdir(parents=True, exist_ok=True)
        for item in DIST_DIR.iterdir():
            dest = GOV_PROPOSAL_DIST / item.name
            if item.is_dir():
                shutil.copytree(item, dest, dirs_exist_ok=True)
            else:
                shutil.copy2(item, dest)
        print(f"[+] Synchronized static bundle to: {GOV_PROPOSAL_DIST}")

    print("[*] Static build completed successfully!")

if __name__ == "__main__":
    build_static_bundle()
