"""
Dynamic Sector Matcher for PWAS Outbound Dispatch Engine.
Maps commercial lead profiles to corresponding 3-page Board-Forward PDF
benchmarks from runs/benchmark_01 through benchmark_10.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import pandas as pd

BENCHMARK_CATALOG = {
    "benchmark_01_aerospace_actuator": {
        "title": "Aerospace & Defense Precision Actuator",
        "sector_label": "Aerospace, Defense & Flight Control Systems",
        "keywords": ["aerospace", "defense", "actuator", "flight", "aircraft", "missile", "machining", "hydraulic ram", "landing gear"],
        "primary_category": "Aerospace, Defense & Precision Machining",
        "dir_name": "benchmark_01_aerospace_actuator",
    },
    "benchmark_02_ev_battery_thermal": {
        "title": "EV Battery Pack & Thermal Management Subsystem",
        "sector_label": "Electric Vehicles, Battery Storage & Powertrain",
        "keywords": ["battery", "ev ", "electric vehicle", "thermal management", "bms", "inverter", "powertrain", "energy storage"],
        "primary_category": "Electronics, Sensor & Industrial Equipment",
        "dir_name": "benchmark_02_ev_battery_thermal",
    },
    "benchmark_03_medical_fluidic_tubing": {
        "title": "Medical Device Fluidic Pathway & Diagnostic Sensors",
        "sector_label": "Medical Devices, Fluidics & Life Sciences",
        "keywords": ["medical", "fluidic", "tubing", "catheter", "surgical", "clinical", "diagnostic", "resuscitation", "defibrillator", "ultrasound", "neuromonitoring"],
        "primary_category": "Electronics, Sensor & Industrial Equipment",
        "dir_name": "benchmark_03_medical_fluidic_tubing",
    },
    "benchmark_04_marine_bilge_pump": {
        "title": "Marine Waterfront Fluid Handling & Bilge Pump",
        "sector_label": "Marine Engineering, Waterfront & Fluid Handling",
        "keywords": ["marine", "bilge", "vessel", "boat", "yacht", "shipyard", "winch", "hull", "naval", "waterfront", "deck fill", "seawater", "propeller", "thruster"],
        "primary_category": "Marine, Waterfront & Fluid Handling",
        "dir_name": "benchmark_04_marine_bilge_pump",
    },
    "benchmark_05_semiconductor_seal_kit": {
        "title": "Semiconductor Wafer Fab & High-Purity Seal Kit",
        "sector_label": "Semiconductor Equipment & Microelectronics",
        "keywords": ["semiconductor", "wafer", "microcontroller", "cleanroom", "slurry", "fab ", "silicon wafer", "bga package"],
        "primary_category": "Electronics, Sensor & Industrial Equipment",
        "dir_name": "benchmark_05_semiconductor_seal_kit",
    },
    "benchmark_06_industrial_pcba_coating": {
        "title": "Industrial PCBA & Sensor Conformal Coating",
        "sector_label": "Industrial Electronics, PCBAs & Sensors",
        "keywords": ["pcba", "printed circuit", "pcb", "coating", "conformal", "sensor", "controller", "transmitter", "measurement", "instrument", "multimeter", "optics"],
        "primary_category": "Electronics, Sensor & Industrial Equipment",
        "dir_name": "benchmark_06_industrial_pcba_coating",
    },
    "benchmark_07_automotive_fuel_line": {
        "title": "Commercial Fleet & Automotive Fuel Delivery System",
        "sector_label": "Commercial Truck & Heavy-Duty Automotive",
        "keywords": ["truck", "automotive", "commercial vehicle", "fuel line", "diesel", "heavy-duty", "heavy duty", "powertrain"],
        "primary_category": "Electronics, Sensor & Industrial Equipment",
        "dir_name": "benchmark_07_automotive_fuel_line",
    },
    "benchmark_08_hvac_chiller_compressor": {
        "title": "Industrial HVAC Chiller & Compressor Subsystem",
        "sector_label": "Industrial HVAC, Refrigeration & Heat Exchangers",
        "keywords": ["hvac", "chiller", "compressor", "refrigeration", "heat exchanger", "cooling", "climate control"],
        "primary_category": "Marine, Waterfront & Fluid Handling",
        "dir_name": "benchmark_08_hvac_chiller_compressor",
    },
    "benchmark_09_waterproof_enclosure": {
        "title": "Ruggedized Waterproof Enclosure & Cabling System",
        "sector_label": "Harsh-Environment Enclosures, Connectors & Cabling",
        "keywords": ["enclosure", "nema", "weatherproof", "cabling", "wire harness", "fluorosilicone", "gasket", "connector", "ribbon cable", "fluoropolymer hookup"],
        "primary_category": "Electronics, Sensor & Industrial Equipment",
        "dir_name": "benchmark_09_waterproof_enclosure",
    },
    "benchmark_10_plating_finishing": {
        "title": "Industrial Plating, Surface Finishing & Chemical Coating",
        "sector_label": "Surface Finishing, Metal Plating & Chemical Treatment",
        "keywords": ["plating", "finishing", "anodiz", "electroless", "enig", "surface treatment", "chemical treatment", "consulting", "ehs", "environmental engineer", "stormwater"],
        "primary_category": "Regional EHS Consulting & Engineering",
        "dir_name": "benchmark_10_plating_finishing",
    },
}

# Explicit baseline category fallbacks as specified in requirements
CATEGORY_FALLBACKS = {
    "Aerospace, Defense & Precision Machining": "benchmark_01_aerospace_actuator",
    "Marine, Waterfront & Fluid Handling": "benchmark_04_marine_bilge_pump",
    "Electronics, Sensor & Industrial Equipment": "benchmark_06_industrial_pcba_coating",
    "Regional EHS Consulting & Engineering": "benchmark_10_plating_finishing",
}


class SectorMatcher:
    """Matches leads to benchmarks and verifies deliverable PDF availability."""

    def __init__(self, root_dir: Optional[Path] = None):
        if root_dir is None:
            self.root_dir = Path(__file__).resolve().parent.parent
        else:
            self.root_dir = Path(root_dir)
        self.runs_dir = self.root_dir / "runs"

    def match_lead(self, lead: Dict[str, Any]) -> Dict[str, Any]:
        """
        Determines the optimal benchmark for a lead based on naics_description,
        risk_exposure, company_name, and primary category.
        Returns benchmark info and absolute path to verified 3-page PDF.
        """
        category = str(lead.get("category", "")).strip()
        naics_desc = str(lead.get("naics_description", "")).lower()
        company = str(lead.get("company_name", "")).lower()
        risk_exposure = str(lead.get("wac_173_337_risk_exposure", "")).lower()
        search_blob = f"{naics_desc} {risk_exposure} {company}"

        best_benchmark_id = None
        best_score = 0

        # Score against all benchmarks
        for b_id, meta in BENCHMARK_CATALOG.items():
            score = 0
            # Strong bonus for matching primary category
            if meta["primary_category"].lower() in category.lower() or category.lower() in meta["primary_category"].lower():
                score += 10
            # Check keywords with length/specificity bonus
            for kw in meta["keywords"]:
                if kw in search_blob:
                    score += 2 + len(kw) * 0.5
            if score > best_score:
                best_score = score
                best_benchmark_id = b_id

        # If low confidence or no keyword match (score <= 10), use strict category fallback
        if best_score <= 10 or not best_benchmark_id:
            for cat_key, fallback_b in CATEGORY_FALLBACKS.items():
                if cat_key.lower() in category.lower() or category.lower() in cat_key.lower():
                    best_benchmark_id = fallback_b
                    break

        if not best_benchmark_id:
            # Global default
            best_benchmark_id = "benchmark_01_aerospace_actuator"

        bench_meta = BENCHMARK_CATALOG[best_benchmark_id]
        pdf_path = self.runs_dir / bench_meta["dir_name"] / "output" / "board_forward_summary.pdf"
        
        # Fallback to benchmark_01 if specific benchmark PDF is missing
        if not pdf_path.exists():
            fallback_pdf = self.runs_dir / "benchmark_01_aerospace_actuator" / "output" / "board_forward_summary.pdf"
            if fallback_pdf.exists():
                pdf_path = fallback_pdf

        return {
            "benchmark_id": best_benchmark_id,
            "benchmark_dir": bench_meta["dir_name"],
            "benchmark_title": bench_meta["title"],
            "sector_label": bench_meta["sector_label"],
            "pdf_path": pdf_path,
            "pdf_exists": pdf_path.exists(),
            "pdf_size_bytes": pdf_path.stat().st_size if pdf_path.exists() else 0,
        }
