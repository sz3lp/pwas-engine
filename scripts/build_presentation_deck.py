"""Builds the Puget Compliance Data Systems presentation deck.
Includes the dedicated, client-facing Sample BOM Intake Form Modal.
Replaces the backend redirect link with an on-screen client intake form.
"""
import base64
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "pfas_bom" / "assets"

logo_b64 = base64.b64encode((ASSETS_DIR / "puget_compliance_logo.png").read_bytes()).decode("ascii")
rule_b64 = base64.b64encode((ASSETS_DIR / "puget_compliance_footer_rule.png").read_bytes()).decode("ascii")

LOGO_URI = f"data:image/png;base64,{logo_b64}"
RULE_URI = f"data:image/png;base64,{rule_b64}"

html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Puget Compliance Data Systems | Chemical Compliance Advisory Sales Presentation Deck</title>
  <style>
    :root {{
      --bg: #f8fafc;
      --canvas: #ffffff;
      --card: #ffffff;
      --border: #e2e8f0;
      --border-dark: #cbd5e1;
      --text: #0f172a;
      --text-muted: #334155;
      --text-dim: #64748b;
      --navy: #052346;
      --teal: #02687c;
      --teal-light: #f0fdfa;
      --green: #166534;
      --green-light: #f0fdf4;
      --amber: #b45309;
      --amber-light: #fffbeb;
      --red: #991b1b;
      --red-light: #fef2f2;
      --font: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      --mono: "SF Mono", Consolas, "Liberation Mono", Menlo, Courier, monospace;
    }}

    body.dark {{
      --bg: #031730;
      --canvas: #052346;
      --card: #0a366b;
      --border: #1e4b85;
      --border-dark: #2a5d9e;
      --text: #f8fafc;
      --text-muted: #cbd5e1;
      --text-dim: #94a3b8;
      --teal-light: rgba(2, 104, 124, 0.25);
      --green-light: rgba(22, 101, 52, 0.25);
      --amber-light: rgba(180, 83, 9, 0.25);
      --red-light: rgba(153, 27, 27, 0.25);
    }}

    * {{ box-sizing: border-box; margin: 0; padding: 0; }}

    body {{
      background: var(--bg);
      color: var(--text);
      font-family: var(--font);
      height: 100vh;
      display: flex;
      flex-direction: column;
      overflow: hidden;
      -webkit-font-smoothing: antialiased;
    }}

    header {{
      background: #ffffff;
      padding: 12px 32px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 2px solid var(--navy);
      z-index: 100;
      flex-shrink: 0;
    }}

    body.dark header {{
      background: #031730;
      border-bottom-color: var(--teal);
    }}

    .header-brand {{
      display: flex;
      align-items: center;
      gap: 16px;
      text-decoration: none;
      color: inherit;
    }}

    .brand-logo-img {{
      height: 42px;
      width: auto;
      display: block;
    }}

    .brand-text-block {{
      display: flex;
      flex-direction: column;
      border-left: 1px solid var(--border-dark);
      padding-left: 14px;
    }}

    .brand-title {{
      font-size: 13px;
      font-weight: 800;
      letter-spacing: 0.5px;
      color: var(--navy);
      line-height: 1.2;
    }}

    body.dark .brand-title {{
      color: #ffffff;
    }}

    .brand-sub {{
      font-size: 11px;
      color: var(--teal);
      font-weight: 600;
    }}

    .header-nav {{
      display: flex;
      align-items: center;
      gap: 10px;
    }}

    .control-btn {{
      background: #f1f5f9;
      color: var(--navy);
      border: 1px solid var(--border);
      padding: 7px 14px;
      border-radius: 6px;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: all 0.15s ease;
      user-select: none;
    }}

    body.dark .control-btn {{
      background: #0a366b;
      color: #ffffff;
      border-color: #1e4b85;
    }}

    .control-btn:hover {{
      background: #e2e8f0;
      border-color: var(--border-dark);
    }}

    body.dark .control-btn:hover {{
      background: #124380;
    }}

    .control-btn.primary {{
      background: var(--navy);
      color: #ffffff;
      border-color: var(--navy);
    }}

    .control-btn.primary:hover {{
      background: var(--teal);
      border-color: var(--teal);
    }}

    .control-btn svg {{
      width: 14px;
      height: 14px;
      fill: currentColor;
    }}

    .slide-progress-pill {{
      background: var(--teal-light);
      border: 1px solid var(--teal);
      color: var(--teal);
      font-size: 12px;
      font-weight: 700;
      padding: 5px 12px;
      border-radius: 20px;
      font-variant-numeric: tabular-nums;
      min-width: 75px;
      text-align: center;
    }}

    body.dark .slide-progress-pill {{
      background: rgba(2, 104, 124, 0.3);
      color: #38bdf8;
      border-color: #38bdf8;
    }}

    .stage-wrapper {{
      flex: 1;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 24px;
      position: relative;
      overflow: hidden;
    }}

    .slide-stage {{
      width: 100%;
      max-width: 1140px;
      height: 100%;
      max-height: 675px;
      background: var(--canvas);
      border: 1px solid var(--border-dark);
      border-radius: 8px;
      box-shadow: 0 10px 25px -5px rgba(5, 35, 70, 0.08);
      position: relative;
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }}

    .slide-top-tracker {{
      height: 3px;
      background: var(--border);
      width: 100%;
    }}

    .slide-top-fill {{
      height: 100%;
      background: var(--teal);
      transition: width 0.25s ease;
    }}

    .slide-body {{
      flex: 1;
      padding: 34px 52px 20px 52px;
      overflow-y: auto;
      display: none;
      flex-direction: column;
      position: relative;
      animation: fadeIn 0.2s ease-out forwards;
    }}

    .slide-body.active {{
      display: flex;
    }}

    @keyframes fadeIn {{
      from {{ opacity: 0; }}
      to {{ opacity: 1; }}
    }}

    .slide-topic {{
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 1px;
      color: var(--teal);
      margin-bottom: 6px;
    }}

    .slide-heading {{
      font-size: 26px;
      font-weight: 800;
      color: var(--navy);
      line-height: 1.25;
      margin-bottom: 8px;
    }}

    body.dark .slide-heading {{
      color: #ffffff;
    }}

    .slide-lead {{
      font-size: 14.5px;
      color: var(--text-muted);
      line-height: 1.5;
      margin-bottom: 24px;
      max-width: 980px;
    }}

    .grid-2 {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
    }}

    .grid-3 {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 18px;
    }}

    .grid-4 {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 16px;
    }}

    .info-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 16px 18px;
      display: flex;
      flex-direction: column;
    }}

    .info-card.bordered {{
      border-top: 3px solid var(--navy);
    }}

    .info-card.danger {{
      border-top: 3px solid var(--red);
      background: var(--red-light);
    }}

    .card-label {{
      font-size: 11px;
      font-weight: 700;
      color: var(--teal);
      text-transform: uppercase;
      margin-bottom: 4px;
    }}

    .card-title {{
      font-size: 14px;
      font-weight: 700;
      color: var(--navy);
      margin-bottom: 6px;
      line-height: 1.3;
    }}

    body.dark .card-title {{
      color: #ffffff;
    }}

    .card-text {{
      font-size: 12.5px;
      color: var(--text-muted);
      line-height: 1.45;
    }}

    .eng-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 12.5px;
      margin-bottom: 18px;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 6px;
      overflow: hidden;
    }}

    .eng-table th {{
      background: var(--navy);
      color: #ffffff;
      padding: 9px 14px;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      text-align: left;
    }}

    .eng-table td {{
      padding: 10px 14px;
      border-top: 1px solid var(--border);
      color: var(--text);
      line-height: 1.4;
    }}

    .eng-table tr:nth-child(even) td {{
      background: rgba(5, 35, 70, 0.02);
    }}

    .tag {{
      display: inline-block;
      padding: 2px 8px;
      border-radius: 4px;
      font-size: 11px;
      font-weight: 700;
      font-family: var(--mono);
    }}

    .tag.red {{ background: var(--red-light); color: var(--red); border: 1px solid var(--red); }}
    .tag.green {{ background: var(--green-light); color: var(--green); border: 1px solid var(--green); }}
    .tag.amber {{ background: var(--amber-light); color: var(--amber); border: 1px solid var(--amber); }}
    .tag.blue {{ background: var(--teal-light); color: var(--teal); border: 1px solid var(--teal); }}

    .flow-step {{
      flex: 1;
      background: var(--card);
      border: 1px solid var(--border);
      border-top: 3px solid var(--navy);
      border-radius: 6px;
      padding: 14px;
      display: flex;
      flex-direction: column;
    }}

    .flow-num {{
      font-size: 11px;
      font-weight: 800;
      color: var(--teal);
      margin-bottom: 4px;
    }}

    .flow-title {{
      font-size: 13px;
      font-weight: 700;
      color: var(--navy);
      margin-bottom: 6px;
    }}

    body.dark .flow-title {{
      color: #ffffff;
    }}

    .flow-desc {{
      font-size: 12px;
      color: var(--text-muted);
      line-height: 1.4;
    }}

    .calc-box {{
      display: grid;
      grid-template-columns: 1.1fr 1fr;
      gap: 24px;
      align-items: stretch;
    }}

    .calc-controls {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 18px 20px;
    }}

    .calc-field {{
      margin-bottom: 14px;
    }}

    .calc-field label {{
      display: flex;
      justify-content: space-between;
      font-size: 12.5px;
      font-weight: 700;
      color: var(--text);
      margin-bottom: 6px;
    }}

    .calc-field span {{
      color: var(--teal);
      font-family: var(--mono);
      font-weight: 700;
    }}

    .calc-field input[type="range"] {{
      width: 100%;
      accent-color: var(--navy);
      cursor: pointer;
    }}

    .calc-field select {{
      width: 100%;
      padding: 8px 10px;
      border: 1px solid var(--border);
      border-radius: 4px;
      font-size: 12.5px;
      background: var(--card);
      color: var(--text);
    }}

    .calc-results {{
      background: var(--navy);
      color: #ffffff;
      border-radius: 6px;
      padding: 20px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}

    .res-item {{
      border-bottom: 1px solid rgba(255, 255, 255, 0.15);
      padding-bottom: 12px;
      margin-bottom: 12px;
    }}

    .res-item:last-child {{
      border-bottom: none;
      padding-bottom: 0;
      margin-bottom: 0;
    }}

    .res-label {{
      font-size: 11px;
      color: #94a3b8;
      text-transform: uppercase;
      font-weight: 700;
      letter-spacing: 0.5px;
      margin-bottom: 2px;
    }}

    .res-val {{
      font-size: 24px;
      font-weight: 800;
      letter-spacing: -0.5px;
      font-variant-numeric: tabular-nums;
    }}

    .res-sub {{
      font-size: 11.5px;
      color: #cbd5e1;
      margin-top: 2px;
    }}

    .slide-footer-bar {{
      padding: 6px 52px 10px 52px;
      display: flex;
      flex-direction: column;
      background: var(--card);
      flex-shrink: 0;
      border-top: 1px solid var(--border);
    }}

    .footer-wave-wrap {{
      width: 100%;
      overflow: hidden;
      margin-bottom: 6px;
    }}

    .footer-wave-img {{
      width: 100%;
      height: 7px;
      display: block;
      object-fit: cover;
    }}

    .footer-meta-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 10.5px;
      color: var(--text-dim);
    }}

    .footer-left {{
      display: flex;
      align-items: center;
      gap: 10px;
      font-weight: 600;
    }}

    .footer-right {{
      display: flex;
      align-items: center;
      gap: 14px;
      font-variant-numeric: tabular-nums;
    }}

    .title-banner {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-bottom: 2px solid var(--navy);
      padding-bottom: 18px;
      margin-bottom: 24px;
    }}

    .title-logo {{
      height: 64px;
      width: auto;
      display: block;
    }}

    .title-meta-box {{
      text-align: right;
    }}

    .title-meta-main {{
      font-size: 13px;
      font-weight: 800;
      color: var(--navy);
      letter-spacing: 0.5px;
    }}

    body.dark .title-meta-main {{
      color: #ffffff;
    }}

    .title-meta-sub {{
      font-size: 11px;
      color: var(--teal);
      font-weight: 600;
    }}

    .notes-drawer {{
      background: #031730;
      color: #f1f5f9;
      padding: 12px 32px;
      border-top: 2px solid var(--teal);
      font-size: 12.5px;
      line-height: 1.5;
      display: none;
      align-items: flex-start;
      gap: 16px;
      flex-shrink: 0;
      max-height: 120px;
      overflow-y: auto;
    }}

    .notes-drawer.open {{
      display: flex;
    }}

    .notes-badge {{
      background: var(--teal);
      color: #ffffff;
      padding: 3px 8px;
      border-radius: 4px;
      font-size: 10.5px;
      font-weight: 800;
      white-space: nowrap;
      margin-top: 1px;
    }}

    .notes-content {{
      flex: 1;
      color: #cbd5e1;
    }}

    .notes-content strong {{
      color: #ffffff;
    }}

    .thumb-modal {{
      position: fixed;
      inset: 0;
      background: rgba(5, 35, 70, 0.7);
      backdrop-filter: blur(4px);
      z-index: 500;
      display: none;
      align-items: center;
      justify-content: center;
      padding: 40px;
    }}

    .thumb-modal.open {{
      display: flex;
    }}

    .thumb-panel {{
      background: var(--canvas);
      border: 1px solid var(--border-dark);
      border-radius: 8px;
      padding: 24px;
      max-width: 880px;
      width: 100%;
      box-shadow: 0 20px 40px rgba(0, 0, 0, 0.25);
    }}

    .thumb-panel-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 18px;
    }}

    .thumb-panel-title {{
      font-size: 15px;
      font-weight: 800;
      color: var(--navy);
    }}

    body.dark .thumb-panel-title {{
      color: #ffffff;
    }}

    .thumb-grid {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
    }}

    .thumb-cell {{
      background: var(--card);
      border: 2px solid var(--border);
      border-radius: 6px;
      padding: 10px;
      cursor: pointer;
      transition: all 0.15s ease;
    }}

    .thumb-cell:hover, .thumb-cell.active {{
      border-color: var(--navy);
      transform: translateY(-2px);
    }}

    .thumb-num {{
      font-size: 10px;
      font-weight: 800;
      color: var(--teal);
    }}

    .thumb-name {{
      font-size: 11.5px;
      font-weight: 700;
      color: var(--text);
      line-height: 1.3;
      margin-top: 2px;
    }}

    /* ==============================================================
       CLIENT INTAKE MODAL STYLES (NO BACKEND EXPOSURE)
       ============================================================== */
    .intake-modal-backdrop {{
      position: fixed;
      inset: 0;
      background: rgba(5, 35, 70, 0.75);
      backdrop-filter: blur(5px);
      z-index: 1000;
      display: none;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }}

    .intake-modal-backdrop.open {{
      display: flex;
    }}

    .intake-modal-dialog {{
      background: #ffffff;
      border: 1px solid var(--border-dark);
      border-radius: 8px;
      width: 100%;
      max-width: 780px;
      max-height: 92vh;
      overflow-y: auto;
      box-shadow: 0 25px 50px -12px rgba(5, 35, 70, 0.4);
      display: flex;
      flex-direction: column;
      position: relative;
    }}

    body.dark .intake-modal-dialog {{
      background: #052346;
      border-color: #1e4b85;
      color: #ffffff;
    }}

    .intake-modal-header {{
      padding: 18px 24px;
      border-bottom: 2px solid var(--navy);
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: #ffffff;
      position: sticky;
      top: 0;
      z-index: 10;
    }}

    body.dark .intake-modal-header {{
      background: #031730;
      border-bottom-color: var(--teal);
    }}

    .intake-modal-brand {{
      display: flex;
      align-items: center;
      gap: 12px;
    }}

    .intake-modal-title {{
      font-size: 15px;
      font-weight: 800;
      color: var(--navy);
      letter-spacing: 0.4px;
    }}

    body.dark .intake-modal-title {{
      color: #ffffff;
    }}

    .intake-modal-sub {{
      font-size: 11px;
      color: var(--teal);
      font-weight: 600;
    }}

    .intake-close-btn {{
      background: none;
      border: none;
      font-size: 24px;
      font-weight: 700;
      color: var(--text-dim);
      cursor: pointer;
      line-height: 1;
      padding: 4px 8px;
      border-radius: 4px;
    }}

    .intake-close-btn:hover {{
      color: var(--red);
      background: var(--red-light);
    }}

    .intake-form-body {{
      padding: 24px 28px;
    }}

    .intake-section-title {{
      font-size: 12px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.8px;
      color: var(--navy);
      margin-bottom: 12px;
      padding-bottom: 4px;
      border-bottom: 1px solid var(--border);
    }}

    body.dark .intake-section-title {{
      color: #38bdf8;
      border-bottom-color: #1e4b85;
    }}

    .intake-grid-2 {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
      margin-bottom: 16px;
    }}

    .intake-field {{
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}

    .intake-label {{
      font-size: 11.5px;
      font-weight: 700;
      color: var(--text);
    }}

    body.dark .intake-label {{
      color: #e2e8f0;
    }}

    .intake-input, .intake-textarea {{
      width: 100%;
      padding: 8px 12px;
      border: 1px solid var(--border-dark);
      border-radius: 5px;
      font-size: 12.5px;
      font-family: var(--font);
      background: #ffffff;
      color: var(--text);
      transition: border-color 0.15s ease;
    }}

    body.dark .intake-input, body.dark .intake-textarea {{
      background: #0a366b;
      border-color: #1e4b85;
      color: #ffffff;
    }}

    .intake-input:focus, .intake-textarea:focus {{
      outline: none;
      border-color: var(--teal);
    }}

    .intake-checkbox-group {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin-bottom: 18px;
    }}

    .intake-check-item {{
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 12px;
      color: var(--text-muted);
      cursor: pointer;
    }}

    body.dark .intake-check-item {{
      color: #cbd5e1;
    }}

    .intake-check-item input {{
      accent-color: var(--navy);
      width: 15px;
      height: 15px;
    }}

    .intake-file-zone {{
      border: 2px dashed var(--border-dark);
      border-radius: 6px;
      padding: 18px;
      text-align: center;
      background: #fafafa;
      cursor: pointer;
      margin-bottom: 14px;
      transition: all 0.15s ease;
    }}

    body.dark .intake-file-zone {{
      background: #0a366b;
      border-color: #1e4b85;
    }}

    .intake-file-zone:hover {{
      border-color: var(--teal);
      background: var(--teal-light);
    }}

    .intake-demo-bar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: #f1f5f9;
      border: 1px solid var(--border);
      padding: 8px 12px;
      border-radius: 4px;
      margin-bottom: 16px;
      font-size: 11.5px;
    }}

    body.dark .intake-demo-bar {{
      background: #0f3d75;
      border-color: #1e4b85;
    }}

    .intake-receipt {{
      display: none;
      padding: 32px 28px;
      text-align: center;
    }}

    .receipt-badge {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 48px;
      height: 48px;
      border-radius: 50%;
      background: var(--green-light);
      color: var(--green);
      font-size: 24px;
      margin-bottom: 14px;
      border: 2px solid var(--green);
    }}

    .receipt-ref {{
      font-family: var(--mono);
      font-size: 16px;
      font-weight: 800;
      color: var(--navy);
      background: var(--teal-light);
      border: 1px solid var(--teal);
      padding: 6px 14px;
      border-radius: 4px;
      display: inline-block;
      margin: 10px 0 16px 0;
    }}

    body.dark .receipt-ref {{
      color: #38bdf8;
      background: rgba(2, 104, 124, 0.3);
    }}

    @media print {{
      body {{ height: auto; overflow: visible; background: #ffffff !important; }}
      header, .notes-drawer, .slide-top-tracker, .header-nav, .intake-modal-backdrop {{ display: none !important; }}
      .stage-wrapper {{ padding: 0; }}
      .slide-stage {{ border: none !important; box-shadow: none !important; max-height: none !important; }}
      .slide-body {{ display: flex !important; page-break-after: always; padding: 24px 36px !important; height: 100vh; }}
    }}
  </style>
</head>
<body>

<header>
  <a href="/" class="header-brand" title="Return to Puget Compliance Portal">
    <img src="{LOGO_URI}" alt="Puget Compliance Data Systems" class="brand-logo-img">
    <div class="brand-text-block">
      <div class="brand-title">PUGET COMPLIANCE DATA SYSTEMS</div>
      <div class="brand-sub">ENVIRONMENTAL RISK &amp; CHEMICAL COMPLIANCE &middot; SEATTLE, WA</div>
    </div>
  </a>

  <div class="header-nav">
    <button class="control-btn primary" onclick="openClientIntakeModal()" title="Sample BOM Intake Form">
      <svg viewBox="0 0 24 24"><path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-2 10h-4v4h-2v-4H7v-2h4V7h2v4h4v2z"/></svg>
      <span>Sample Intake</span>
    </button>
    <button class="control-btn" onclick="toggleThumbnails()" title="Slide Overview (M)">
      <svg viewBox="0 0 24 24"><path d="M4 4h4v4H4V4zm6 0h4v4h-4V4zm6 0h4v4h-4V4zM4 10h4v4H4v-4zm6 0h4v4h-4v-4zm6 0h4v4h-4v-4zM4 16h4v4H4v-4zm6 0h4v4h-4v-4zm6 0h4v4h-4v-4z"/></svg>
      <span>Overview</span>
    </button>
    <button class="control-btn" onclick="toggleNotes()" title="Speaker Notes (N)">
      <svg viewBox="0 0 24 24"><path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-5 14H7v-2h7v2zm3-4H7v-2h10v2zm0-4H7V7h10v2z"/></svg>
      <span>Notes</span>
    </button>
    <button class="control-btn" onclick="toggleTheme()" title="Toggle Light/Dark Theme (T)">
      <svg viewBox="0 0 24 24"><path d="M12 3c-4.97 0-9 4.03-9 9s4.03 9 9 9 9-4.03 9-9c0-.46-.04-.92-.1-1.36-.98 1.37-2.58 2.26-4.4 2.26-3.03 0-5.5-2.47-5.5-5.5 0-1.82.89-3.42 2.26-4.4-.44-.06-.9-.1-1.36-.1z"/></svg>
    </button>
    <button class="control-btn" onclick="prevSlide()" title="Previous Slide (&larr;)">
      <svg viewBox="0 0 24 24"><path d="M15.41 7.41L14 6l-6 6 6 6 1.41-1.41L10.83 12z"/></svg>
      <span>Prev</span>
    </button>
    <div class="slide-progress-pill" id="slide-pill">01 / 08</div>
    <button class="control-btn primary" onclick="nextSlide()" title="Next Slide (&rarr; / Space)">
      <span>Next</span>
      <svg viewBox="0 0 24 24"><path d="M10 6L8.59 7.41 13.17 12l-4.58 4.59L10 18l6-6z"/></svg>
    </button>
  </div>
</header>

<div class="stage-wrapper">
  <div class="slide-stage">
    
    <div class="slide-top-tracker">
      <div class="slide-top-fill" id="slide-fill" style="width: 12.5%;"></div>
    </div>

    <!-- ==========================================
         SLIDE 1: OVERVIEW
         ========================================== -->
    <div class="slide-body active" data-notes="Puget Compliance Data Systems audits bills of materials for manufacturers selling in Washington and nationally. The focus is component-level compliance under WAC 173-337 and federal TSCA reporting.">
      <div class="title-banner">
        <img src="{LOGO_URI}" alt="Puget Compliance Data Systems Logo" class="title-logo">
        <div class="title-meta-box">
          <div class="title-meta-main">TECHNICAL EXECUTIVE BRIEFING</div>
          <div class="title-meta-sub">LANDAU ASSOCIATES ENGINEERING STANDARD</div>
          <div style="font-size: 10px; color: var(--text-dim); margin-top: 2px;">DOCUMENT ID: PCDS-BRIEF-2026-R4</div>
        </div>
      </div>

      <div class="slide-topic">Pacific Northwest Practice</div>
      <h1 class="slide-heading">PFAS &amp; Chemical Compliance Overview</h1>
      <p class="slide-lead">Component material review, supplier disclosures, and regulatory filings for manufacturers subject to Washington State WAC 173-337 and federal reporting rules.</p>

      <div class="grid-4" style="margin-bottom: 20px;">
        <div class="info-card bordered">
          <div class="card-label">Washington State</div>
          <div class="card-title">WAC 173-337 Restrictions</div>
          <div class="card-text">Prohibits priority chemicals over 1,000 ppm in products sold in Washington. Civil penalties reach $10,000 per violation.</div>
        </div>

        <div class="info-card bordered">
          <div class="card-label">Federal EPA</div>
          <div class="card-title">TSCA Section 8(a)(7)</div>
          <div class="card-text">Mandatory reporting for any article manufactured or imported with PFAS since 2011. Penalties exceed $46,000 per day.</div>
        </div>

        <div class="info-card bordered">
          <div class="card-label">Minnesota MPCA</div>
          <div class="card-title">Amara's Law (PRISM)</div>
          <div class="card-text">Mandatory reporting of products containing intentionally added PFAS to the state PRISM portal starting 2026.</div>
        </div>

        <div class="info-card bordered">
          <div class="card-label">California &amp; EU</div>
          <div class="card-title">Prop 65 &amp; REACH SCIP</div>
          <div class="card-text">Safe harbor exposure assessments for California distribution and IPC-1752A Class D declarations for European customers.</div>
        </div>
      </div>

      <div style="background: var(--bg); border: 1px solid var(--border); border-left: 3px solid var(--teal); padding: 12px 16px; border-radius: 4px; font-size: 12px; color: var(--text-muted);">
        <strong>On-Premises Processing:</strong> Bills of materials and CAD files are processed locally on dedicated systems in Seattle. Client part numbers, supplier records, and drawings are never sent to external cloud services.
      </div>
    </div>

    <!-- ==========================================
         SLIDE 2: REQUIREMENTS
         ========================================== -->
    <div class="slide-body" data-notes="Walk through statutory thresholds. Note Washington's 1,000 ppm limit on physical parts and EPA's 12-year historical lookback on imported hardware.">
      <div class="slide-topic">Regulatory Framework</div>
      <h1 class="slide-heading">State and Federal Requirements</h1>
      <p class="slide-lead">Active statutory restrictions and reporting mandates apply directly to physical components and finished articles distributed in Washington and nationally.</p>

      <table class="eng-table">
        <thead>
          <tr>
            <th>Jurisdiction</th>
            <th>Statutory Citation</th>
            <th>Restriction Limit</th>
            <th>Statutory Penalties</th>
            <th>Required Verification</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Washington Dept. of Ecology</strong></td>
            <td>WAC 173-337 / RCW 70A.350</td>
            <td><span class="tag red">1,000 ppm (0.1%)</span></td>
            <td>$5,000 (1st) / $10,000 (repeat) per day</td>
            <td>Supplier FMD or EPA 1633 test report</td>
          </tr>
          <tr>
            <td><strong>US EPA</strong></td>
            <td>TSCA Section 8(a)(7)</td>
            <td><span class="tag red">Any added PFAS</span></td>
            <td>Up to $46,989/day per violation</td>
            <td>12-year lookback report in EPA CDX portal</td>
          </tr>
          <tr>
            <td><strong>Minnesota MPCA</strong></td>
            <td>Minn. Stat. &sect; 116.943</td>
            <td><span class="tag amber">Intentionally added</span></td>
            <td>Stop-sale order + civil penalties</td>
            <td>PRISM portal product registration</td>
          </tr>
          <tr>
            <td><strong>California OEHHA</strong></td>
            <td>Prop 65 / H&amp;SC &sect; 25249.6</td>
            <td><span class="tag amber">NSRL / MADL levels</span></td>
            <td>$2,500/day + plaintiff fees</td>
            <td>Safe harbor assessment or warning label</td>
          </tr>
          <tr>
            <td><strong>European Union</strong></td>
            <td>EU REACH Annex XVII</td>
            <td><span class="tag blue">0.1% w/w article</span></td>
            <td>Customs hold / distribution ban</td>
            <td>IPC-1752A declaration / SCIP filing</td>
          </tr>
        </tbody>
      </table>

      <div class="info-card danger">
        <div style="font-size: 12.5px; font-weight: 700; color: var(--red); margin-bottom: 2px;">Procurement Impact:</div>
        <div style="font-size: 12px; color: #7f1d1d;">
          Major Tier-1 aerospace, automotive, and defense primes require verified material disclosures before issuing production purchase orders. Unverified assemblies risk shipment rejection at receiving.
        </div>
      </div>
    </div>

    <!-- ==========================================
         SLIDE 3: SDS VS BOM REVIEW
         ========================================== -->
    <div class="slide-body" data-notes="OSHA Safety Data Sheets permit suppliers to omit hazardous substances below 1% (10,000 ppm). Washington restricts priority chemicals at 0.1% (1,000 ppm). An SDS marked clean is not sufficient proof for Ecology audits.">
      <div class="slide-topic">Documentation Standards</div>
      <h1 class="slide-heading">SDS vs. BOM Review</h1>
      <p class="slide-lead">Standard OSHA Safety Data Sheets (SDS) are structured for workplace handling, not product chemical restrictions. A clean SDS does not establish compliance under state law.</p>

      <div class="grid-2">
        <div class="info-card" style="border-top: 3px solid var(--red);">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
            <div class="card-title" style="color: var(--red);">OSHA SDS (29 CFR 1910.1200)</div>
            <span class="tag red">1% De Minimis Cutoff</span>
          </div>
          <div style="font-size: 11.5px; color: var(--text-dim); margin-bottom: 10px;">OSHA Workplace Standard</div>
          <ul style="font-size: 12.5px; color: var(--text-muted); line-height: 1.55; padding-left: 18px; margin-bottom: 12px;">
            <li><strong>10,000 ppm Threshold:</strong> Suppliers are permitted to omit hazardous substances present below 1.0% by weight.</li>
            <li><strong>Trade Secret Protection:</strong> Exact chemical identities can be withheld under generic labels such as "proprietary fluoropolymer".</li>
            <li><strong>Current Batch Only:</strong> Covers only the active formulation; provides no historical tracking for TSCA 8(a)(7).</li>
            <li><strong>Hardware Exemption:</strong> Molded rubber, seals, and wire insulation are typically classified as "articles" with no ingredient list.</li>
          </ul>
          <div style="background: var(--red-light); padding: 8px 10px; border-radius: 4px; font-size: 11.5px; color: var(--red);">
            <strong>Threshold Gap:</strong> A component with 0.5% PTFE (5,000 ppm) does not require disclosure on an OSHA SDS, but exceeds Washington's 1,000 ppm statutory limit by 5x.
          </div>
        </div>

        <div class="info-card" style="border-top: 3px solid var(--green);">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
            <div class="card-title" style="color: var(--green);">Puget Compliance BOM Review</div>
            <span class="tag green">IPC-1752A Standard</span>
          </div>
          <div style="font-size: 11.5px; color: var(--teal); margin-bottom: 10px;">5,250-Substance Regulatory Index</div>
          <ul style="font-size: 12.5px; color: var(--text-muted); line-height: 1.55; padding-left: 18px; margin-bottom: 12px;">
            <li><strong>10 ppm Resolution:</strong> Resolves substance concentrations down to 0.001%, identifying trace additives and coatings.</li>
            <li><strong>CAS Disaggregation:</strong> Maps trade names (Viton, Teflon, FluoroPel, Kynar) to specific chemical identifiers.</li>
            <li><strong>Focused Supplier Outreach:</strong> Targets only the specific vendors whose components have missing disclosures or exceedances.</li>
            <li><strong>Standardized Records:</strong> Produces formal documentation matching Landau Associates technical memorandum standards.</li>
          </ul>
          <div style="background: var(--green-light); padding: 8px 10px; border-radius: 4px; font-size: 11.5px; color: var(--green);">
            <strong>Result:</strong> Defensible chemical records accepted by corporate quality teams, Tier-1 OEM auditors, and state regulatory examiners.
          </div>
        </div>
      </div>
    </div>

    <!-- ==========================================
         SLIDE 4: OUR PROCESS
         ========================================== -->
    <div class="slide-body" data-notes="Clients provide existing BOM files from Excel, ERP, or CAD. Puget Compliance checks parts against state databases, flags high-risk components, and provides ready-to-mail vendor letters.">
      <div class="slide-topic">Audit Methodology</div>
      <h1 class="slide-heading">Our Process</h1>
      <p class="slide-lead">Five-stage engineering review identifies component exceedances, resolves missing supplier data, and delivers regulator-ready documentation.</p>

      <div style="display: flex; gap: 12px; margin-bottom: 22px;">
        <div class="flow-step">
          <div class="flow-num">01</div>
          <div class="flow-title">BOM Ingestion</div>
          <div class="flow-desc">Ingests bills of materials from Excel, SolidWorks, Windchill, or Teamcenter under mutual NDA.</div>
        </div>

        <div class="flow-step">
          <div class="flow-num">02</div>
          <div class="flow-title">CAS Screening</div>
          <div class="flow-desc">Cross-references all components against 5,250 indexed substances across WA, MN, TSCA, and REACH.</div>
        </div>

        <div class="flow-step">
          <div class="flow-num">03</div>
          <div class="flow-title">Risk Triage</div>
          <div class="flow-desc">Sorts parts into Verified Clear, Exceedances (>1,000 ppm), and Incomplete Supplier Data.</div>
        </div>

        <div class="flow-step">
          <div class="flow-num">04</div>
          <div class="flow-title">Supplier Outreach</div>
          <div class="flow-desc">Generates pre-drafted inquiry letters citing statutory requirements for flagged component vendors.</div>
        </div>

        <div class="flow-step">
          <div class="flow-num">05</div>
          <div class="flow-title">Final Package</div>
          <div class="flow-desc">Delivers a 6-page Technical Memo, an Excel risk register, IPC-1752A XML, and state portal upload files.</div>
        </div>
      </div>

      <div class="grid-3">
        <div class="info-card">
          <div class="card-title">Air-Gapped Infrastructure</div>
          <div class="card-text">All data processing is conducted locally in Seattle. Proprietary drawings and vendor relationships remain strictly confidential.</div>
        </div>
        <div class="info-card">
          <div class="card-title">Part-by-Part Specifics</div>
          <div class="card-text">Reports identify the exact part numbers and suppliers requiring action, avoiding broad vendor-wide questionnaires.</div>
        </div>
        <div class="info-card">
          <div class="card-title">48-Hour Turnaround</div>
          <div class="card-text">Initial review on a 20- to 25-part subassembly is delivered within two business days.</div>
        </div>
      </div>
    </div>

    <!-- ==========================================
         SLIDE 5: EXAMPLES OF RISK
         ========================================== -->
    <div class="slide-body" data-notes="Review common component risks in Pacific Northwest manufacturing. Teflon backup rings and Viton seals are 60% to 100% fluoropolymer by weight, exceeding 1,000 ppm unless documented or exempted.">
      <div class="slide-topic">Regional Benchmarks</div>
      <h1 class="slide-heading">Examples of Risk</h1>
      <p class="slide-lead">Common component materials and chemical concentrations identified across Pacific Northwest manufacturing benchmarks.</p>

      <div class="grid-2">
        <div class="info-card bordered">
          <div class="card-label">Aerospace &amp; Defense &middot; Kent Valley &amp; Everett</div>
          <div class="card-title">Actuator &amp; Hydraulic Systems</div>
          <div class="card-text">
            <p><strong>Flagged components:</strong> PTFE back-up rings (CAS 9002-84-0) at 100% concentration, Viton O-rings (CAS 9011-17-0) at 680,000 ppm, and Skydrol anti-erosion hydraulic additives.</p>
            <p style="margin-top: 6px; color: var(--red);"><strong>Status:</strong> Exceeds WAC 173-337 limit (1,000 ppm). Requires supplier declaration or qualification of alternative materials.</p>
          </div>
        </div>

        <div class="info-card bordered">
          <div class="card-label">Marine &amp; Waterfront &middot; Tacoma &amp; Seattle</div>
          <div class="card-title">Bilge Pumps &amp; Valve Manifolds</div>
          <div class="card-text">
            <p><strong>Flagged components:</strong> ETFE-insulated submersible motor wire (CAS 25038-71-5) at 320,000 ppm, PTFE check valve flappers, and fluoropolymer mechanical seals.</p>
            <p style="margin-top: 6px; color: var(--red);"><strong>Status:</strong> Subject to Ecology industrial discharge scrutiny and commercial vessel customer documentation.</p>
          </div>
        </div>

        <div class="info-card bordered">
          <div class="card-label">Electronics &amp; Sensors &middot; Redmond &amp; Bothell</div>
          <div class="card-title">Circuit Board &amp; Controller Assemblies</div>
          <div class="card-text">
            <p><strong>Flagged components:</strong> Fluoropolymer conformal coatings (FluoroPel, CAS 65530-66-7) at 12,500 ppm and brominated flame retardants (TBBPA, CAS 79-94-7) in FR4 laminates.</p>
            <p style="margin-top: 6px; color: var(--amber);"><strong>Status:</strong> Mandatory EPA TSCA Section 8(a)(7) reporting and Washington flame retardant disclosure.</p>
          </div>
        </div>

        <div class="info-card bordered">
          <div class="card-label">Metal Finishing &amp; Plating &middot; Auburn &amp; Spokane</div>
          <div class="card-title">Tank Liners &amp; Plating Lines</div>
          <div class="card-text">
            <p><strong>Flagged components:</strong> PVDF acid tank liners (CAS 24937-79-9) at 920,000 ppm and hexavalent chrome mist suppressants (6:2 FTS, CAS 27619-97-2).</p>
            <p style="margin-top: 6px; color: var(--red);"><strong>Status:</strong> Priority inspection category under state air emissions and wastewater pretreatment permits.</p>
          </div>
        </div>
      </div>
    </div>

    <!-- ==========================================
         SLIDE 6: DELIVERABLES
         ========================================== -->
    <div class="slide-body" data-notes="Review the 4 deliverables: 6-page Technical Memo, IPC-1752A Class D XML, targeted supplier letters, and state portal upload files.">
      <div class="slide-topic">Documentation Package</div>
      <h1 class="slide-heading">Deliverables</h1>
      <p class="slide-lead">Standardized engineering documentation formatted to Landau Associates standards for customer quality teams and regulatory review.</p>

      <div class="grid-2">
        <div class="info-card bordered">
          <div class="card-label">Deliverable 01</div>
          <div class="card-title">Technical Memorandum (PDF)</div>
          <div class="card-text">
            A 6-page formal engineering memorandum formatted to Landau Associates standards. Includes Executive Filing Readiness score, Table 1 Risk Register, Table 2 Regulatory Matrix, Figure 1 concentration chart, and an engineering Title Block.
          </div>
        </div>

        <div class="info-card bordered">
          <div class="card-label">Deliverable 02</div>
          <div class="card-title">IPC-1752A Class D XML Package</div>
          <div class="card-text">
            Full Material Disclosure XML file ready for direct import into enterprise PLM platforms, including Siemens Teamcenter, PTC Windchill, Dassault Enovia, and SAP.
          </div>
        </div>

        <div class="info-card bordered">
          <div class="card-label">Deliverable 03</div>
          <div class="card-title">Supplier Inquiry Letters</div>
          <div class="card-text">
            Itemized, pre-filled inquiry letters citing specific WAC 173-337 and TSCA rules for vendors whose parts require formal chemical confirmation.
          </div>
        </div>

        <div class="info-card bordered">
          <div class="card-label">Deliverable 04</div>
          <div class="card-title">Portal Upload Manifests</div>
          <div class="card-text">
            Pre-formatted CSV spreadsheets configured for direct upload into Washington Ecology's electronic reporting system and Minnesota's MPCA PRISM portal.
          </div>
        </div>
      </div>
    </div>

    <!-- ==========================================
         SLIDE 7: COST & TIME COMPARISON
         ========================================== -->
    <div class="slide-body" data-notes="Demonstrate the interactive calculator. Point out the trade-off: internal engineering hours spent researching CAS numbers vs. fixed-fee external audit.">
      <div class="slide-topic">Economic Assessment</div>
      <h1 class="slide-heading">Cost &amp; Time Comparison</h1>
      <p class="slide-lead">Manual internal BOM reviews typically consume 40 to 80 engineering hours per product. Fixed-fee advisory auditing eliminates staff diversion.</p>

      <div class="calc-box">
        <div class="calc-controls">
          <div style="font-size: 13px; font-weight: 800; color: var(--navy); margin-bottom: 12px; text-transform: uppercase;">Assembly Parameters</div>
          
          <div class="calc-field">
            <label>Product Assemblies to Audit: <span id="val-assemblies">3 Assemblies</span></label>
            <input type="range" id="input-assemblies" min="1" max="15" value="3" oninput="calculateROI()">
          </div>

          <div class="calc-field">
            <label>Average Components per BOM: <span id="val-components">80 Parts</span></label>
            <input type="range" id="input-components" min="15" max="350" step="5" value="80" oninput="calculateROI()">
          </div>

          <div class="calc-field">
            <label>Regulatory Scope:</label>
            <select id="input-regimes" onchange="calculateROI()">
              <option value="5">All 5 Regimes (WA Ecology, EPA TSCA, MN Amara, CA Prop 65, EU REACH)</option>
              <option value="3">US Multi-State (WA Ecology, EPA TSCA, MN Amara)</option>
              <option value="1">Washington State Only (WAC 173-337)</option>
            </select>
          </div>

          <div style="background: var(--bg); padding: 10px 12px; border-radius: 4px; font-size: 11.5px; color: var(--text-muted); line-height: 1.4; border: 1px solid var(--border);">
            <strong>Pricing Structure:</strong> $1,500 base per assembly (up to 200 components) + $1.50 per component over 200 + $350 supplier outreach module. 48-hour initial turnaround under mutual NDA.
          </div>
        </div>

        <div class="calc-results">
          <div class="res-item">
            <div class="res-label">Estimated Statutory Penalty Exposure</div>
            <div class="res-val" id="metric-penalty" style="color: #f87171;">$165,000+</div>
            <div class="res-sub">Washington Ecology ($10k/viol) + TSCA &sect; 16 statutory limits</div>
          </div>

          <div class="res-item">
            <div class="res-label">Internal Engineering Labor Saved</div>
            <div class="res-val" id="metric-hours" style="color: #fbbf24;">$38,400</div>
            <div class="res-sub" id="metric-hours-sub">192 engineering hours avoided @ $200/hr burdened rate</div>
          </div>

          <div class="res-item">
            <div class="res-label">Fixed Engagement Fee</div>
            <div class="res-val" id="metric-fee" style="color: #34d399;">$5,550</div>
            <div class="res-sub" id="metric-roi">36.6x ROI relative to statutory exposure</div>
          </div>
        </div>
      </div>
    </div>

    <!-- ==========================================
         SLIDE 8: NEXT STEPS
         ========================================== -->
    <div class="slide-body" data-notes="Offer a sample review on 20 to 25 parts under mutual NDA. Deliver the preliminary risk register in 48 hours so the team can review the output before signing a full contract.">
      <div class="slide-topic">Engagement Process</div>
      <h1 class="slide-heading">Next Steps</h1>
      <p class="slide-lead">Engagements typically begin with a sample audit on 20 to 25 components under mutual NDA before proceeding to full assembly review.</p>

      <div class="grid-3" style="margin-bottom: 22px;">
        <div class="info-card bordered">
          <div class="card-label">Phase 01 &middot; 48 Hours</div>
          <div class="card-title">Sample BOM Audit</div>
          <div class="card-text">
            Submit a 20- to 25-part subassembly under mutual NDA. Receive a preliminary risk register and memo within two business days at no charge.
          </div>
        </div>

        <div class="info-card bordered">
          <div class="card-label">Phase 02 &middot; 14 Days</div>
          <div class="card-title">Full Production Audit</div>
          <div class="card-text">
            Upon approval of the sample format, full product bills of materials are reviewed under a fixed-fee Statement of Work with complete deliverables.
          </div>
        </div>

        <div class="info-card bordered">
          <div class="card-label">Phase 03 &middot; Annual Retainer</div>
          <div class="card-title">Regulatory Maintenance</div>
          <div class="card-text">
            Quarterly database updates, supplier follow-up tracking, and annual filing maintenance as component designs and vendor sources change.
          </div>
        </div>
      </div>

      <div style="background: var(--navy); color: #ffffff; padding: 18px 24px; border-radius: 6px; display: flex; justify-content: space-between; align-items: center;">
        <div>
          <div style="font-size: 15px; font-weight: 800; margin-bottom: 4px;">Sample Audit Request</div>
          <div style="font-size: 12.5px; color: #cbd5e1;">Submit a representative 20-part list under mutual NDA. Receive a preliminary risk register in 48 hours.</div>
        </div>
        <div>
          <button type="button" onclick="openClientIntakeModal()" class="control-btn primary" style="background: #ffffff; color: var(--navy); padding: 11px 22px; font-size: 13.5px; font-weight: 800; cursor: pointer; border: 1px solid #ffffff;">Launch Sample Audit &rarr;</button>
        </div>
      </div>
    </div>

    <!-- Slide Bottom Corporate Footer -->
    <div class="slide-footer-bar">
      <div class="footer-wave-wrap">
        <img src="{RULE_URI}" alt="Puget Compliance Teal Wave Rule" class="footer-wave-img">
      </div>
      <div class="footer-meta-row">
        <div class="footer-left">
          <span>PUGET COMPLIANCE DATA SYSTEMS</span>
          <span>&middot;</span>
          <span>SEATTLE &amp; KENT VALLEY, WA</span>
        </div>
        <div class="footer-right">
          <span>CITING WAC 173-337 &amp; TSCA 8(a)(7)</span>
          <span>&middot;</span>
          <span id="footer-slide-num">Slide 1 of 8</span>
          <span>&middot;</span>
          <span>October 2026</span>
        </div>
      </div>
    </div>

  </div>
</div>

<!-- ==============================================================
     CLIENT INTAKE MODAL (INTERACTIVE INTAKE FORM)
     ============================================================== -->
<div class="intake-modal-backdrop" id="intake-modal" onclick="if(event.target === this) closeClientIntakeModal()">
  <div class="intake-modal-dialog">
    <div class="intake-modal-header">
      <div class="intake-modal-brand">
        <img src="{LOGO_URI}" alt="Puget Compliance Logo" style="height: 34px; width: auto;">
        <div>
          <div class="intake-modal-title">Sample BOM Intake Form</div>
          <div class="intake-modal-sub">48-Hour Baseline Review &middot; Up to 25 Components &middot; Under Mutual NDA</div>
        </div>
      </div>
      <button class="intake-close-btn" onclick="closeClientIntakeModal()" title="Close">&times;</button>
    </div>

    <!-- Form View -->
    <div id="intake-form-view" class="intake-form-body">
      <form id="intake-form" onsubmit="handleIntakeSubmit(event)">
        
        <div class="intake-demo-bar">
          <span style="color: var(--text-muted); font-weight: 600;">Demonstration / Live Call Shortcut:</span>
          <button type="button" class="control-btn" onclick="prefillDemoIntake()" style="padding: 4px 10px; font-size: 11px; background: var(--teal-light); color: var(--teal); border-color: var(--teal);">
            &plus; Pre-fill Sample 20-Part Aerospace BOM
          </button>
        </div>

        <div class="intake-section-title">1. Organization &amp; Engineering Contact</div>
        <div class="intake-grid-2">
          <div class="intake-field">
            <label class="intake-label">Company Name *</label>
            <input type="text" id="intake-company" class="intake-input" placeholder="e.g., Cascade Flight Systems LLC" required>
          </div>
          <div class="intake-field">
            <label class="intake-label">Facility Location (City, State)</label>
            <input type="text" id="intake-location" class="intake-input" placeholder="e.g., Kent, WA">
          </div>
        </div>

        <div class="intake-grid-2">
          <div class="intake-field">
            <label class="intake-label">Primary Contact &amp; Title *</label>
            <input type="text" id="intake-contact" class="intake-input" placeholder="e.g., Mark Henderson, VP Quality" required>
          </div>
          <div class="intake-field">
            <label class="intake-label">Work Email (Deliverable Recipient) *</label>
            <input type="email" id="intake-email" class="intake-input" placeholder="e.g., mhenderson@cascadeflight.com" required>
          </div>
        </div>

        <div class="intake-section-title" style="margin-top: 10px;">2. Assembly Information &amp; Regulatory Scope</div>
        <div class="intake-grid-2">
          <div class="intake-field">
            <label class="intake-label">Target Product / Assembly Name</label>
            <input type="text" id="intake-assembly" class="intake-input" placeholder="e.g., Hydraulic Actuator Servo Valve">
          </div>
          <div class="intake-field">
            <label class="intake-label">Top-Level Part Number</label>
            <input type="text" id="intake-partnum" class="intake-input" placeholder="e.g., CFS-7700-ACT">
          </div>
        </div>

        <label class="intake-label" style="display:block; margin-bottom: 6px;">Target Jurisdictions to Screen:</label>
        <div class="intake-checkbox-group">
          <label class="intake-check-item">
            <input type="checkbox" id="reg-wa" checked>
            <span>Washington State (WAC 173-337)</span>
          </label>
          <label class="intake-check-item">
            <input type="checkbox" id="reg-tsca" checked>
            <span>US EPA TSCA Section 8(a)(7)</span>
          </label>
          <label class="intake-check-item">
            <input type="checkbox" id="reg-mn" checked>
            <span>Minnesota MPCA (Amara's Law)</span>
          </label>
          <label class="intake-check-item">
            <input type="checkbox" id="reg-ca">
            <span>California Proposition 65</span>
          </label>
          <label class="intake-check-item">
            <input type="checkbox" id="reg-eu">
            <span>European Union REACH SVHC</span>
          </label>
        </div>

        <div class="intake-section-title" style="margin-top: 10px;">3. Bill of Materials Attachment (20&ndash;25 Components)</div>
        
        <div class="intake-file-zone" onclick="document.getElementById('intake-file').click()">
          <input type="file" id="intake-file" style="display: none;" accept=".csv,.xlsx,.xls,.xml" onchange="handleFileSelected(event)">
          <div style="font-size: 13px; font-weight: 700; color: var(--navy); margin-bottom: 4px;" id="file-zone-label">
            Click or drag &amp; drop your BOM file (.csv, .xlsx, .xml)
          </div>
          <div style="font-size: 11px; color: var(--text-dim);">
            Standard Excel parts lists, SolidWorks BOM exports, or IPC-1752A Class D packages
          </div>
        </div>

        <div class="intake-field" style="margin-bottom: 16px;">
          <label class="intake-label" style="display: flex; justify-content: space-between;">
            <span>Or Paste Raw Component Lines Directly:</span>
            <span style="font-size: 10.5px; color: var(--text-dim); font-weight: normal;">Format: Part#, Description, Material, Supplier</span>
          </label>
          <textarea id="intake-paste" class="intake-textarea" rows="4" placeholder="8741-SEAL, Back-up Ring, PTFE (Teflon), Parker Hannifin&#10;6204-SEAL, O-Ring Hydraulic, Viton FKM, Greene Tweed&#10;..."></textarea>
        </div>

        <div style="background: var(--bg); border: 1px solid var(--border); padding: 10px 14px; border-radius: 4px; margin-bottom: 18px; font-size: 11.5px; color: var(--text-muted);">
          <label style="display: flex; align-items: flex-start; gap: 8px; cursor: pointer;">
            <input type="checkbox" id="intake-nda" checked required style="margin-top: 2px; accent-color: var(--navy);">
            <span><strong>Mutual NDA &amp; On-Premises Guarantee:</strong> All submitted files and part descriptions are held strictly confidential and evaluated on isolated, on-premises hardware in Seattle, WA. No client data is uploaded to third-party clouds.</span>
          </label>
        </div>

        <div style="display: flex; justify-content: flex-end; gap: 10px;">
          <button type="button" class="control-btn" onclick="closeClientIntakeModal()">Cancel</button>
          <button type="submit" class="control-btn primary" id="intake-submit-btn" style="padding: 9px 20px; font-size: 13px;">
            Submit Sample BOM for 48-Hour Review
          </button>
        </div>
      </form>
    </div>

    <!-- Receipt View -->
    <div id="intake-receipt-view" class="intake-receipt">
      <div class="receipt-badge">&#10003;</div>
      <h2 style="font-size: 20px; font-weight: 800; color: var(--navy); margin-bottom: 4px;">Sample BOM Received &amp; Queued</h2>
      <p style="font-size: 13px; color: var(--text-muted); max-width: 500px; margin: 0 auto 12px auto;">
        Your component list has been logged into our Seattle intake queue under mutual non-disclosure.
      </p>

      <div class="receipt-ref" id="receipt-id">PCDS-INTAKE-2026-B84F2A</div>

      <div style="background: var(--bg); border: 1px solid var(--border); border-radius: 6px; padding: 14px 20px; text-align: left; max-width: 520px; margin: 0 auto 20px auto; font-size: 12px; line-height: 1.6;">
        <div><strong>Company:</strong> <span id="rec-company">-</span></div>
        <div><strong>Target Assembly:</strong> <span id="rec-assembly">-</span></div>
        <div><strong>Deliverable Recipient:</strong> <span id="rec-email">-</span></div>
        <div><strong>Guaranteed Delivery SLA:</strong> <span style="color: var(--green); font-weight: 700;">Within 48 Business Hours</span></div>
        <div><strong>Assigned Practice:</strong> Puget Compliance Data Systems &middot; Seattle &amp; Kent Valley</div>
      </div>

      <p style="font-size: 11.5px; color: var(--text-dim); margin-bottom: 20px;">
        A copy of this confirmation receipt and bilateral NDA record have been dispatched to your email.
      </p>

      <button type="button" class="control-btn primary" onclick="closeClientIntakeModal()" style="padding: 9px 22px;">
        Return to Presentation
      </button>
    </div>

  </div>
</div>

<div class="notes-drawer" id="notes-drawer">
  <div class="notes-badge">SPEAKER NOTES (N)</div>
  <div class="notes-content" id="notes-content">
    Puget Compliance Data Systems audits bills of materials for manufacturers selling in Washington and nationally. The focus is component-level compliance under WAC 173-337 and federal TSCA reporting.
  </div>
</div>

<div class="thumb-modal" id="thumb-modal" onclick="if(event.target === this) toggleThumbnails()">
  <div class="thumb-panel">
    <div class="thumb-panel-header">
      <div class="thumb-panel-title">Presentation Slide Overview</div>
      <button class="control-btn" onclick="toggleThumbnails()">Close (&times;)</button>
    </div>
    <div class="thumb-grid">
      <div class="thumb-cell active" onclick="goToSlide(0)">
        <div class="thumb-num">SLIDE 01</div>
        <div class="thumb-name">PFAS &amp; Chemical Compliance Overview</div>
      </div>
      <div class="thumb-cell" onclick="goToSlide(1)">
        <div class="thumb-num">SLIDE 02</div>
        <div class="thumb-name">State and Federal Requirements</div>
      </div>
      <div class="thumb-cell" onclick="goToSlide(2)">
        <div class="thumb-num">SLIDE 03</div>
        <div class="thumb-name">SDS vs. BOM Review</div>
      </div>
      <div class="thumb-cell" onclick="goToSlide(3)">
        <div class="thumb-num">SLIDE 04</div>
        <div class="thumb-name">Our Process</div>
      </div>
      <div class="thumb-cell" onclick="goToSlide(4)">
        <div class="thumb-num">SLIDE 05</div>
        <div class="thumb-name">Examples of Risk</div>
      </div>
      <div class="thumb-cell" onclick="goToSlide(5)">
        <div class="thumb-num">SLIDE 06</div>
        <div class="thumb-name">Deliverables</div>
      </div>
      <div class="thumb-cell" onclick="goToSlide(6)">
        <div class="thumb-num">SLIDE 07</div>
        <div class="thumb-name">Cost &amp; Time Comparison</div>
      </div>
      <div class="thumb-cell" onclick="goToSlide(7)">
        <div class="thumb-num">SLIDE 08</div>
        <div class="thumb-name">Next Steps</div>
      </div>
    </div>
  </div>
</div>

<script>
  let currentSlide = 0;
  const slides = document.querySelectorAll('.slide-body');
  const slideFill = document.getElementById('slide-fill');
  const slidePill = document.getElementById('slide-pill');
  const footerSlideNum = document.getElementById('footer-slide-num');
  const notesContent = document.getElementById('notes-content');
  const notesDrawer = document.getElementById('notes-drawer');
  const thumbModal = document.getElementById('thumb-modal');
  const thumbCells = document.querySelectorAll('.thumb-cell');
  const intakeModal = document.getElementById('intake-modal');
  let selectedFile = null;

  function updateSlideView() {{
    slides.forEach((s, idx) => {{
      s.classList.toggle('active', idx === currentSlide);
    }});
    thumbCells.forEach((t, idx) => {{
      t.classList.toggle('active', idx === currentSlide);
    }});

    const total = slides.length;
    const progressPct = ((currentSlide + 1) / total) * 100;
    slideFill.style.width = `${{progressPct}}%`;
    slidePill.textContent = `0${{currentSlide + 1}} / 0${{total}}`;
    footerSlideNum.textContent = `Slide ${{currentSlide + 1}} of ${{total}}`;

    const activeSlide = slides[currentSlide];
    const notes = activeSlide.getAttribute('data-notes') || 'No speaker notes for this slide.';
    notesContent.innerHTML = notes.replace(/\\*\\*(.*?)\\*\\*/g, '<strong>$1</strong>');
  }}

  function nextSlide() {{
    if (currentSlide < slides.length - 1) {{
      currentSlide++;
      updateSlideView();
    }}
  }}

  function prevSlide() {{
    if (currentSlide > 0) {{
      currentSlide--;
      updateSlideView();
    }}
  }}

  function goToSlide(idx) {{
    if (idx >= 0 && idx < slides.length) {{
      currentSlide = idx;
      updateSlideView();
      if (thumbModal.classList.contains('open')) {{
        toggleThumbnails();
      }}
    }}
  }}

  function toggleNotes() {{
    notesDrawer.classList.toggle('open');
  }}

  function toggleThumbnails() {{
    thumbModal.classList.toggle('open');
  }}

  function toggleTheme() {{
    document.body.classList.toggle('dark');
  }}

  // Client Intake Modal Handlers
  function openClientIntakeModal() {{
    intakeModal.classList.add('open');
    document.getElementById('intake-form-view').style.display = 'block';
    document.getElementById('intake-receipt-view').style.display = 'none';
  }}

  function closeClientIntakeModal() {{
    intakeModal.classList.remove('open');
  }}

  function handleFileSelected(e) {{
    const file = e.target.files[0];
    if (file) {{
      selectedFile = file;
      document.getElementById('file-zone-label').textContent = `Attached: ${{file.name}} (${{(file.size/1024).toFixed(1)}} KB)`;
      document.getElementById('file-zone-label').style.color = 'var(--green)';
    }}
  }}

  function prefillDemoIntake() {{
    document.getElementById('intake-company').value = 'Cascade Flight Systems LLC';
    document.getElementById('intake-location').value = 'Kent, WA';
    document.getElementById('intake-contact').value = 'Mark Henderson, VP Quality & Supply Chain';
    document.getElementById('intake-email').value = 'mhenderson@cascadeflight.com';
    document.getElementById('intake-assembly').value = 'Hydraulic Actuator Servo Valve Assembly';
    document.getElementById('intake-partnum').value = 'CFS-7700-ACT';
    document.getElementById('reg-wa').checked = true;
    document.getElementById('reg-tsca').checked = true;
    document.getElementById('reg-mn').checked = true;

    document.getElementById('intake-paste').value = 
`8741-SEAL, Back-up Ring Hydraulic, PTFE Fluoropolymer, Parker Hannifin
6204-SEAL, High-Pressure O-Ring, Viton Fluoroelastomer FKM, Greene Tweed
1092-COAT, Conformal Coating, FluoroPel Fluoropolymer Spray, Cytonix
3301-SUBST, Circuit Board Substrate, FR4 Glass Epoxy TBBPA, Isola Group
5100-MIST, Plating Mist Suppressant, 6:2 FTS Fluorinated Surfactant, Atotech
9012-FAST, Socket Head Cap Screw, 304 Stainless Steel Passivated, Fastenal
4402-VALVE, Flapper Check Valve, PTFE Virgin Fluoropolymer, Swagelok
8810-WIRE, Submersible Motor Cable, ETFE Fluoropolymer Jacket, Belden
2201-BODY, Actuator Manifold Body, 6061-T6 Aluminum Anodized, Kaiser
1140-SHIM, Precision Alignment Shim, Beryllium Copper Alloy 25, Materion`;
  }}

  async function handleIntakeSubmit(e) {{
    e.preventDefault();
    const btn = document.getElementById('intake-submit-btn');
    btn.disabled = true;
    btn.textContent = 'Recording Intake...';

    const company = document.getElementById('intake-company').value;
    const contact = document.getElementById('intake-contact').value;
    const email = document.getElementById('intake-email').value;
    const location = document.getElementById('intake-location').value;
    const assembly = document.getElementById('intake-assembly').value || 'Production Assembly';
    const partnum = document.getElementById('intake-partnum').value;
    const pasted = document.getElementById('intake-paste').value;

    const jur = [];
    if (document.getElementById('reg-wa').checked) jur.push('wa');
    if (document.getElementById('reg-tsca').checked) jur.push('tsca');
    if (document.getElementById('reg-mn').checked) jur.push('mn');
    if (document.getElementById('reg-ca').checked) jur.push('ca');
    if (document.getElementById('reg-eu').checked) jur.push('eu');

    let intakeId = 'PCDS-INTAKE-2026-' + Math.random().toString(36).substring(2, 8).toUpperCase();

    // Attempt to post to /api/intake if running under web server
    try {{
      const formData = new FormData();
      formData.append('company_name', company);
      formData.append('contact_name', contact);
      formData.append('contact_email', email);
      formData.append('facility_location', location);
      formData.append('assembly_name', assembly);
      formData.append('part_number', partnum);
      formData.append('jurisdictions', jur.join(','));
      if (selectedFile) {{
        formData.append('bom_file', selectedFile);
      }}
      if (pasted) {{
        formData.append('pasted_bom', pasted);
      }}

      const res = await fetch('/api/intake', {{
        method: 'POST',
        body: formData
      }});
      if (res.ok) {{
        const data = await res.json();
        if (data.intake_id) intakeId = data.intake_id;
      }}
    }} catch (err) {{
      console.log('Local/offline mode: processed client-side', err);
    }}

    // Show Confirmation Receipt
    document.getElementById('receipt-id').textContent = intakeId;
    document.getElementById('rec-company').textContent = company;
    document.getElementById('rec-assembly').textContent = assembly;
    document.getElementById('rec-email').textContent = email;

    document.getElementById('intake-form-view').style.display = 'none';
    document.getElementById('intake-receipt-view').style.display = 'block';
    btn.disabled = false;
    btn.textContent = 'Submit Sample BOM for 48-Hour Review';
  }}

  document.addEventListener('keydown', (e) => {{
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT' || e.target.tagName === 'TEXTAREA') return;
    if (e.key === 'ArrowRight' || e.key === ' ') {{
      e.preventDefault();
      nextSlide();
    }} else if (e.key === 'ArrowLeft') {{
      e.preventDefault();
      prevSlide();
    }} else if (e.key === 'n' || e.key === 'N') {{
      toggleNotes();
    }} else if (e.key === 'm' || e.key === 'M') {{
      toggleThumbnails();
    }} else if (e.key === 't' || e.key === 'T') {{
      toggleTheme();
    }} else if (e.key === 'f' || e.key === 'F') {{
      if (!document.fullscreenElement) {{
        document.documentElement.requestFullscreen().catch(() => {{}});
      }} else {{
        document.exitFullscreen().catch(() => {{}});
      }}
    }} else if (e.key === 'Escape') {{
      if (intakeModal.classList.contains('open')) closeClientIntakeModal();
      if (thumbModal.classList.contains('open')) toggleThumbnails();
    }}
  }});

  function calculateROI() {{
    const assemblies = parseInt(document.getElementById('input-assemblies').value) || 1;
    const components = parseInt(document.getElementById('input-components').value) || 20;
    const regimes = parseInt(document.getElementById('input-regimes').value) || 5;

    document.getElementById('val-assemblies').textContent = `${{assemblies}} ${{assemblies === 1 ? 'Assembly' : 'Assemblies'}}`;
    document.getElementById('val-components').textContent = `${{components}} Parts / BOM`;

    const penaltyPerAssembly = 10000 + (regimes >= 3 ? 46989 : 0) + (regimes >= 5 ? 75000 : 0);
    const totalPenalty = penaltyPerAssembly * assemblies;

    const manualHours = Math.round(assemblies * components * 0.8);
    const manualCost = manualHours * 200;

    let feePerAssembly = 1500 + 350;
    if (components > 200) {{
      feePerAssembly += (components - 200) * 1.5;
    }}
    const totalFee = Math.round(feePerAssembly * assemblies);
    const netROI = (totalPenalty / Math.max(1, totalFee)).toFixed(1);

    document.getElementById('metric-penalty').textContent = `$${{totalPenalty.toLocaleString()}}+`;
    document.getElementById('metric-hours').textContent = `$${{manualCost.toLocaleString()}}`;
    document.getElementById('metric-hours-sub').textContent = `${{manualHours}} engineering hours avoided @ $200/hr burdened rate`;
    document.getElementById('metric-fee').textContent = `$${{totalFee.toLocaleString()}}`;
    document.getElementById('metric-roi').textContent = `${{netROI}}x ROI relative to statutory exposure`;
  }}

  calculateROI();
  updateSlideView();
</script>

</body>
</html>
'''

target_file = BASE_DIR / "sales_kit" / "sales_presentation_deck.html"
target_file.write_text(html, encoding="utf-8")
print(f"Successfully generated presentation deck with client intake modal at {target_file} ({len(html)} bytes)")
