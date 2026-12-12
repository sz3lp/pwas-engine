"""
10-Sector Industrial Benchmark Suite Generator.
Synthesizes 10 realistic multi-level BOMs and synthetic supplier SDS documentation
representing major Pacific Northwest and national manufacturing sectors:
1. Aerospace Hydraulic Actuator
2. EV Battery Pack Thermal System
3. Medical Diagnostic Fluid Tubing
4. Marine Bilge Pump & Valve Assembly
5. Semiconductor Vacuum Chamber Seal Kit
6. Industrial PCB Assembly with Fluoropolymer Conformal Coating
7. Automotive High-Pressure Fuel Line
8. Commercial HVAC Chiller Compressor
9. Outdoor Waterproof Protective Enclosure
10. Precision Metal Finishing & Plating Assembly

For each sector, executes the complete compliance pipeline across all 5 jurisdictions,
producing 50+ client-ready deliverables (Board PDFs, Risk Registers, Chase Packs, State Manifests).
"""

import json
import os
import shutil
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from pfas_bom.pipeline import execute_audit

BENCHMARKS_DIR = ROOT_DIR / "benchmarks"
RUNS_DIR = ROOT_DIR / "runs"


SECTORS = [
    {
        "id": "benchmark_01_aerospace_actuator",
        "name": "Aerospace Hydraulic Actuator Assembly",
        "client": "Cascade Flight Systems LLC (Kent, WA)",
        "sector": "Aerospace & Defense",
        "components": [
            ("ACT-101", "Cylinder Body Housing", "Aluminum 7075-T6 anodized", "Alcoa Fasteners", 1, "EA", "Rev C", "TOP"),
            ("ACT-102", "Actuator Piston Rod", "4340 Alloy Steel with Hexavalent Chromium Plate", "Hytek Finishes", 1, "EA", "Rev B", "ACT-101"),
            ("ACT-103", "High-Pressure Dynamic Rod Seal", "Polytetrafluoroethylene (PTFE, CAS 9002-84-0) backup ring", "Greene Tweed Aerospace", 2, "EA", "Rev A", "ACT-102"),
            ("ACT-104", "Hydraulic Piston O-Ring", "Fluoroelastomer (Viton / FKM copolymer, CAS 9011-17-0)", "Parker Hannifin O-Ring Division", 2, "EA", "Rev A", "ACT-102"),
            ("ACT-105", "Skydrol Hydraulic Fluid Charge", "Phosphate ester blend with Potassium Perfluorobutanesulfonate (PFBS, CAS 375-73-5)", "Eastman Aviation Fluids", 1, "GL", "Rev 2", "ACT-101"),
            ("ACT-106", "Rod Scraper Wiper Ring", "FKM Fluoroelastomer wiper", "Freudenberg Sealing Tech", 1, "EA", "Rev 1", "ACT-101"),
            ("ACT-107", "Hydraulic Port Fitting", "Titanium Ti-6Al-4V", "Titanium Precision Machining", 4, "EA", "Rev A", "ACT-101"),
            ("ACT-108", "Internal Return Spring", "17-7PH Stainless Steel Passivated", "Associated Spring", 1, "EA", "Rev 1", "ACT-101"),
        ],
        "sds_declarations": {
            "sds_greene_tweed_ptfe.txt": """
SAFETY DATA SHEET / SUPPLIER DECLARATION
Product: High-Performance PTFE Backup Ring (PN: ACT-103)
Supplier: Greene Tweed Aerospace, Kent Valley Facility
Substance Identification:
- Chemical Name: Polytetrafluoroethylene (PTFE)
- CAS Number: 9002-84-0
- Weight Concentration: > 99.5%
- Precursor Residuals: Trace Perfluorooctanoic acid (PFOA, CAS 335-67-1) < 25 ppb.
Regulatory Classification:
Subject to US EPA TSCA Section 8(a)(7) reporting rules and Washington State Safer Products Act (WAC 173-337).
""",
            "sds_parker_fkm_seal.txt": """
TECHNICAL SPECIFICATION & SDS
Product: Aerospace Fluid Seal Compound V0747-75 (PN: ACT-104)
Supplier: Parker Hannifin Seal Group
Chemical Composition:
- Vinylidene fluoride-hexafluoropropylene copolymer (FKM, CAS 9011-17-0): 75-80 wt%
- Carbon black: 15-20 wt%
- Calcium hydroxide: 3-5 wt%
Compliance Notice:
Contains fluorinated synthetic elastomer polymer. In scope for Minnesota Minn. Stat. § 116.943 (Amara's Law).
""",
            "sds_eastman_skydrol_fluid.txt": """
SAFETY DATA SHEET
Product: Skydrol PE-5 Aviation Hydraulic Fluid (PN: ACT-105)
Supplier: Eastman Chemical Company
Active Ingredients:
- Tributyl phosphate: 60-70%
- Dibutyl phenyl phosphate: 20-30%
- Anti-erosion fluorinated additive: Potassium perfluorobutanesulfonate (PFBS, CAS 375-73-5): 0.1-0.5 wt%
Statutory Warnings:
Contains PFBS (CAS 375-73-5). Regulated under TSCA 8(a)(7), EU REACH SVHC, and WAC 173-337.
"""
        }
    },
    {
        "id": "benchmark_02_ev_battery_thermal",
        "name": "EV Battery Pack Thermal Management System",
        "client": "Northwest Electric Powertrain Corp (Vancouver, WA)",
        "sector": "Electric Vehicles & Clean Tech",
        "components": [
            ("EV-201", "Cold Plate Extruded Channelling", "Aluminum 3003 with fluoropolymer anti-corrosion barrier", "Brazeway Extrusions", 2, "EA", "Rev 2", "TOP"),
            ("EV-202", "Thermal Interface Gap Pad", "Silicone matrix filled with PTFE micro-powder (CAS 9002-84-0)", "Bergquist Henkel", 8, "EA", "Rev C", "EV-201"),
            ("EV-203", "Dielectric Coolant Fluid", "Methyl nonafluorobutyl ether (HFE-7100, CAS 163702-07-6)", "3M Engineered Fluids", 15, "L", "Rev A", "EV-201"),
            ("EV-204", "Module Compression Pad", "Polyurethane foam with organohalogen flame retardant (TCPP, CAS 13674-84-5)", "Rogers Corporation", 12, "EA", "Rev 1", "EV-201"),
            ("EV-205", "Thermal Runaway Aerogel Barrier", "Silica aerogel with PTFE binder (CAS 9002-84-0)", "Aspen Aerogels", 4, "EA", "Rev B", "EV-201"),
            ("EV-206", "High-Voltage Busbar Insulation", "ETFE fluoropolymer heat shrink tubing (CAS 25038-71-5)", "TE Connectivity", 6, "EA", "Rev A", "EV-201"),
            ("EV-207", "Coolant Quick-Disconnect Coupling", "Glass-filled PA66 with FKM O-rings (CAS 9011-17-0)", "CPC Colder Products", 4, "EA", "Rev 1", "EV-201"),
            ("EV-208", "Battery Enclosure Perimeter Seal", "EPDM Synthetic Rubber (Zero intentionally added PFAS)", "Parker Chomerics", 1, "EA", "Rev D", "TOP"),
        ],
        "sds_declarations": {
            "sds_3m_hfe7100.txt": """
SAFETY DATA SHEET
Product: Novec 7100 Engineered Fluid (PN: EV-203)
Supplier: 3M Industrial Chemical Solutions
Ingredients:
- Methyl nonafluorobutyl ether: CAS 163702-07-6 (50-70%)
- Methyl nonafluoroisobutyl ether: CAS 163702-05-4 (30-50%)
Regulatory Scope:
Subject to TSCA Section 8(a)(7) mandatory reporting and Minnesota Amara's Law (Minn. Stat. § 116.943).
""",
            "sds_rogers_foam.txt": """
PRODUCT CHEMICAL DECLARATION
Product: PORON EV Flame Retardant Compression Pad (PN: EV-204)
Supplier: Rogers Corporation
Composition:
- Polyurethane elastomer: 85-92%
- Flame retardant: Tris(2-chloro-1-methylethyl) phosphate (TCPP, CAS 13674-84-5): 8-12%
State Notice:
Contains TCPP flame retardant restricted under Washington State Safer Products Act (WAC 173-337-110).
"""
        }
    },
    {
        "id": "benchmark_03_medical_fluidic_tubing",
        "name": "Medical Diagnostic Fluidic Tubing & Manifold",
        "client": "Sound Diagnostics Biomedical (Bothell, WA)",
        "sector": "Medical Devices & Life Sciences",
        "components": [
            ("MED-301", "Peristaltic Pump Tubing", "Fluorinated Ethylene Propylene (FEP, CAS 25067-11-2)", "Saint-Gobain Medical", 4, "FT", "Rev A", "TOP"),
            ("MED-302", "Reagent Distribution Manifold", "Perfluoroalkoxy Alkane (PFA, CAS 26655-00-5)", "Idex Health & Science", 1, "EA", "Rev 2", "TOP"),
            ("MED-303", "Waste Aspiration Line", "Polyvinylidene Fluoride (PVDF, CAS 24937-79-9)", "Arkema Fluoropolymers", 6, "FT", "Rev 1", "TOP"),
            ("MED-304", "Optical Flow Cell Chamber", "Quartz glass with fluoropolymer hydrophobic coating", "Starna Cells", 2, "EA", "Rev A", "MED-302"),
            ("MED-305", "Pinch Valve Elastomer Sleeve", "Medical Grade Platinum-Cured Silicone (PFAS-Free)", "Cole-Parmer", 4, "EA", "Rev 1", "MED-301"),
            ("MED-306", "Luer Lock Fluid Connector", "Polycarbonate with Di(2-ethylhexyl) phthalate (DEHP, CAS 117-81-7)", "Nordson Medical", 8, "EA", "Rev B", "MED-301"),
            ("MED-307", "Sample Barbed Fittings", "Virgin Polypropylene resin (Certified No PFAS)", "Qosina Corp", 12, "EA", "Rev 1", "MED-302"),
        ],
        "sds_declarations": {
            "sds_saint_gobain_fep.txt": """
TECHNICAL SPECIFICATION & REGULATORY CERTIFICATE
Product: Tygon FEP Fluoropolymer Medical Tubing (PN: MED-301)
Supplier: Saint-Gobain Life Sciences
Material: Fluorinated Ethylene Propylene Copolymer (CAS 25067-11-2)
Purity: 100% Virgin FEP Resin
Statutory Regulatory Disclosure:
In scope for TSCA Section 8(a)(7) historical reporting and Washington Safer Products Act (WAC 173-337).
""",
            "sds_nordson_luer.txt": """
CERTIFICATE OF COMPLIANCE
Product: Medical Male Luer Lock Connector (PN: MED-306)
Supplier: Nordson Medical
Plasticizer Disclosure:
Contains Bis(2-ethylhexyl) phthalate (DEHP, CAS 117-81-7) at approximately 1.5 wt%.
Notice: Regulated under WAC 173-337 (WA Phthalates Rule) and California Proposition 65.
"""
        }
    },
    {
        "id": "benchmark_04_marine_bilge_pump",
        "name": "Marine Bilge Pump & Valve Assembly",
        "client": "Salish Maritime Propulsion (Tacoma, WA)",
        "sector": "Marine & Shipbuilding",
        "components": [
            ("MAR-401", "Submersible Impeller Housing", "Nickel Aluminum Bronze (C95400)", "Tacoma Brass Foundry", 1, "EA", "Rev 3", "TOP"),
            ("MAR-402", "Shaft Mechanical Face Seal", "Silicon Carbide with FKM Fluoroelastomer (CAS 9011-17-0) boot", "John Crane Marine", 1, "EA", "Rev B", "MAR-401"),
            ("MAR-403", "Non-Return Check Valve Flapper", "PTFE-faced neoprene flapper (PTFE CAS 9002-84-0)", "Conbraco Marine", 1, "EA", "Rev 1", "MAR-401"),
            ("MAR-404", "Motor Housing Top Shell", "Marine Al 5052 with superhydrophobic fluoropolymer powder coat", "Tiger Drylac", 1, "EA", "Rev A", "MAR-401"),
            ("MAR-405", "Submersible Electric Cable", "ETFE Fluoropolymer insulated conductors (CAS 25038-71-5)", "Anixter Marine Cable", 15, "FT", "Rev 2", "MAR-401"),
            ("MAR-406", "Impeller Drive Shaft", "Nitronic 50 High-Strength Stainless Steel", "Carpenter Technology", 1, "EA", "Rev A", "MAR-401"),
            ("MAR-407", "Housing O-Ring Kit", "Nitrile Buna-N 70 Durometer (No intentionally added PFAS)", "Apple Rubber Products", 2, "EA", "Rev 1", "MAR-401"),
            ("MAR-408", "Electronic Float Switch Arm", "Polypropylene with hermetic reed switch", "Rule ITT Marine", 1, "EA", "Rev 1", "TOP"),
        ],
        "sds_declarations": {
            "sds_john_crane_seal.txt": """
PRODUCT SAFETY DATA SHEET
Product: Marine Type 21 Mechanical Seal (PN: MAR-402)
Supplier: John Crane Sealing Systems
Composition:
- Silicon carbide mating ring: 45%
- Carbon primary ring: 35%
- Secondary sealing bellows: Viton / FKM Fluoroelastomer (CAS 9011-17-0): 20%
Regulatory Notice:
Fluorinated elastomer subject to TSCA 8(a)(7) and Minnesota Amara's Law reporting.
"""
        }
    },
    {
        "id": "benchmark_05_semiconductor_seal_kit",
        "name": "Semiconductor Vacuum Chamber Seal Kit",
        "client": "Rainier Semiconductor Precision (Vancouver, WA)",
        "sector": "Semiconductor & Advanced Electronics",
        "components": [
            ("SEMI-501", "Chamber Door Slit Valve Gate Seal", "Perfluoroelastomer (FFKM / Kalrez, CAS 9002-84-0)", "DuPont Kalrez", 1, "EA", "Rev 4", "TOP"),
            ("SEMI-502", "Turbomolecular Pump Inlet O-Ring", "FKM Fluoroelastomer (CAS 9011-17-0)", "Pfeiffer Vacuum", 2, "EA", "Rev 2", "TOP"),
            ("SEMI-503", "Wafer Lift Bellows Seal", "Modified PTFE Virgin Compound (CAS 9002-84-0)", "Entegris Inc", 1, "EA", "Rev A", "TOP"),
            ("SEMI-504", "Plasma Etch Gas Line VCR Gasket", "Nickel 200 with silver plating", "Swagelok Northwest", 8, "EA", "Rev 1", "TOP"),
            ("SEMI-505", "High-Vacuum Lubricating Grease", "Perfluoropolyether synthetic oil with PTFE thickener (PFPE, CAS 60164-51-4)", "Krytox Lubricants", 1, "TU", "Rev B", "TOP"),
            ("SEMI-506", "Chamber Viewport Window", "Fused Silica Quartz with FKM edge cushioning", "MDC Precision", 2, "EA", "Rev 1", "TOP"),
            ("SEMI-507", "Exhaust Scrubber Liners", "Polyvinylidene Fluoride sheet (PVDF, CAS 24937-79-9)", "Simona America", 2, "EA", "Rev A", "TOP"),
        ],
        "sds_declarations": {
            "sds_krytox_grease.txt": """
TECHNICAL SPECIFICATION & SDS
Product: Krytox LVP High-Vacuum Grease (PN: SEMI-505)
Supplier: Chemours Company
Chemical Identity:
- Perfluoropolyether (PFPE oil): CAS 60164-51-4 (70-80 wt%)
- Polytetrafluoroethylene (PTFE micro-powder): CAS 9002-84-0 (20-30 wt%)
Statutory Mandate:
PFAS class lubricant subject to US EPA TSCA Section 8(a)(7) and Minnesota Minn. Stat. § 116.943.
""",
            "sds_dupont_kalrez.txt": """
CERTIFICATE OF ANALYSIS
Product: Kalrez 9100 Plasma Resistant FFKM Seal (PN: SEMI-501)
Supplier: DuPont de Nemours
Composition: Fully fluorinated perfluoroelastomer (FFKM polymer, CAS 9002-84-0)
Regulatory Note: In scope for federal TSCA 8(a)(7) article reporting.
"""
        }
    },
    {
        "id": "benchmark_06_industrial_pcba_coating",
        "name": "Industrial PCBA with Conformal Coating",
        "client": "Olympic Embedded Controls (Redmond, WA)",
        "sector": "Industrial Electronics & IoT",
        "components": [
            ("PCB-601", "8-Layer Rigid FR4 Circuit Board", "FR-4 Epoxy laminate containing Tetrabromobisphenol A (TBBPA, CAS 79-94-7)", "TTM Technologies", 1, "EA", "Rev D", "TOP"),
            ("PCB-602", "Hydrophobic Conformal Coating", "FluoroPel fluoropolymer coating solution (PTFE fluorocoat, CAS 9002-84-0)", "Cytonix LLC", 1, "EA", "Rev 1", "PCB-601"),
            ("PCB-603", "High-Density Board-to-Board Connector", "Liquid Crystal Polymer (LCP) with gold pins", "Samtec", 2, "EA", "Rev A", "PCB-601"),
            ("PCB-604", "Industrial Microcontroller IC", "Epoxy molding compound with organophosphate flame retardant", "STMicroelectronics", 1, "EA", "Rev 2", "PCB-601"),
            ("PCB-605", "Thermal Interface Gap Filler", "Boron Nitride filled silicone elastomer (No PFAS)", "Laird Thermal Materials", 2, "EA", "Rev 1", "PCB-601"),
            ("PCB-606", "SMD Ceramic Decoupling Capacitors", "Barium titanate with lead-free tin terminals", "Murata Electronics", 24, "EA", "Rev 1", "PCB-601"),
            ("PCB-607", "Solder Joint Assembly", "SAC305 Alloy (96.5% Sn, 3.0% Ag, 0.5% Cu)", "AIM Solder", 1, "EA", "Rev 1", "PCB-601"),
        ],
        "sds_declarations": {
            "sds_cytonix_fluoropel.txt": """
SAFETY DATA SHEET
Product: FluoroPel 504 Conformal Coating (PN: PCB-602)
Supplier: Cytonix LLC
Active Chemical Content:
- Fluorinated copolymer resin: Polytetrafluoroethylene derivative (CAS 9002-84-0): 4 wt%
- Fluorinated solvent carrier: Fluorinated alkyl ethers (CAS 163702-07-6): 96 wt%
Statutory Warning:
Subject to TSCA 8(a)(7) reporting, Minnesota Amara's Law, and WA WAC 173-337 priority chemical regulations.
""",
            "sds_ttm_fr4.txt": """
MATERIAL DECLARATION
Product: High-Tg FR-4 PCB Core (PN: PCB-601)
Supplier: TTM Technologies
Flame Retardant Content:
- Reactive brominated flame retardant: Tetrabromobisphenol A (TBBPA, CAS 79-94-7): 12-16% in cured epoxy resin.
Notice: TBBPA is a restricted organohalogen flame retardant under WAC 173-337-110 (Cycle 1).
"""
        }
    },
    {
        "id": "benchmark_07_automotive_fuel_line",
        "name": "Automotive High-Pressure Multi-Layer Fuel Line",
        "client": "Cascade Automotive Powertrain (Spokane, WA)",
        "sector": "Automotive & Heavy Vehicles",
        "components": [
            ("FUL-701", "Multi-Layer Fuel Line Inner Barrier", "Terpolymer of TFE, HFP and VDF (THV fluoroplastic, CAS 54602-07-2)", "Dyneon / 3M Automotive", 1, "EA", "Rev C", "TOP"),
            ("FUL-702", "Intermediate Elastomer Damping Layer", "Epichlorohydrin rubber (ECO)", "Zeon Chemicals", 1, "EA", "Rev 1", "FUL-701"),
            ("FUL-703", "Outer Abrasion Protection Jacket", "Polyamide 12 (Nylon 12, PA12)", "Evonik Industries", 1, "EA", "Rev 2", "FUL-701"),
            ("FUL-704", "Fuel Quick Connector Coupler Body", "PA66 30% Glass Filled", "TI Fluid Systems", 2, "EA", "Rev A", "TOP"),
            ("FUL-705", "Quick Connector Primary Internal O-Ring", "Fluoroelastomer FKM copolymer (CAS 9011-17-0)", "Freudenberg Sealing Tech", 2, "EA", "Rev 1", "FUL-704"),
            ("FUL-706", "Quick Connector Secondary Low-Temp O-Ring", "Fluorosilicone rubber (FVMQ, CAS 63148-56-1)", "Dow Silicones", 2, "EA", "Rev 1", "FUL-704"),
            ("FUL-707", "Spring Retaining Lock Clip", "Polyoxymethylene (POM / Acetal)", "DuPont Delrin", 2, "EA", "Rev 1", "FUL-704"),
            ("FUL-708", "Mounting Bracket Assembly", "Zinc plated stamped steel", "Stamping Solutions", 2, "EA", "Rev 1", "TOP"),
        ],
        "sds_declarations": {
            "sds_dyneon_thv.txt": """
TECHNICAL DATA SHEET
Product: Dyneon THV 500G Fluoroplastic (PN: FUL-701)
Supplier: 3M Advanced Materials Division
Chemical Identity:
Tetrafluoroethylene-hexafluoropropylene-vinylidene fluoride terpolymer (THV, CAS 54602-07-2)
Function: Ultra-low permeation hydrocarbon fuel barrier layer.
Regulatory Compliance:
Reportable PFAS substance under TSCA Section 8(a)(7) and Minn. Stat. § 116.943.
""",
            "sds_dow_fluorosilicone.txt": """
SAFETY DATA SHEET
Product: Silastic FL 40-9201 Fluorosilicone Rubber (PN: FUL-706)
Supplier: Dow Silicones Corporation
Ingredients:
Trifluoropropyl methyl siloxane polymer (CAS 63148-56-1): 65-75%
Amorphous fumed silica: 20-30%
Regulatory Scope:
Contains fluorinated siloxane polymer. Evaluated under WAC 173-337 and TSCA 8(a)(7).
"""
        }
    },
    {
        "id": "benchmark_08_hvac_chiller_compressor",
        "name": "Commercial HVAC Screw Chiller Compressor",
        "client": "Evergreen Climate Solutions (Everett, WA)",
        "sector": "HVAC & Commercial Buildings",
        "components": [
            ("HVC-801", "Compressor Cast Iron Rotor Housing", "Ductile Iron Class 65-45-12", "Waupaca Foundry", 1, "EA", "Rev 3", "TOP"),
            ("HVC-802", "Twin Helical Rotary Screw Rotors", "Forged alloy steel 4140 precision ground", "Kobe Steel", 2, "EA", "Rev 2", "HVC-801"),
            ("HVC-803", "Fluorinated Refrigerant Working Fluid", "1,1,1,2-Tetrafluoroethane (R-134a, CAS 811-97-2)", "Chemours Refrigerants", 45, "LB", "Rev A", "TOP"),
            ("HVC-804", "Polyolester Compressor Lubricant", "Synthetic POE oil with Perfluorobutanesulfonic acid additive (PFBS, CAS 375-73-5)", "Lubrizol CPI", 5, "GL", "Rev 1", "TOP"),
            ("HVC-805", "Shaft Mechanical Face Seal", "Silicon carbide with PTFE dynamic backup ring (CAS 9002-84-0)", "EagleBurgmann", 1, "EA", "Rev B", "HVC-801"),
            ("HVC-806", "Compressor Flange Gasket Set", "Compressed aramid fiber with NBR binder (No PFAS)", "Garlock Sealing", 4, "EA", "Rev 1", "HVC-801"),
            ("HVC-807", "Solenoic Expansion Valve Diaphragm", "Viton / FKM Fluoroelastomer (CAS 9011-17-0)", "Danfoss Climate Solutions", 2, "EA", "Rev 1", "TOP"),
            ("HVC-808", "Control Wiring Harness", "Crosslinked Polyethylene (XLPE) jacketing (No PFAS)", "Belden Cable", 1, "EA", "Rev 2", "TOP"),
        ],
        "sds_declarations": {
            "sds_chemours_r134a.txt": """
SAFETY DATA SHEET
Product: Freon 134a Refrigerant (PN: HVC-803)
Supplier: The Chemours Company
Chemical Name: 1,1,1,2-Tetrafluoroethane (HFC-134a)
CAS Number: 811-97-2
Formula: C2H2F4
Regulatory Notice:
Hydrofluorocarbon subject to EPA AIM Act phasedown and mandatory historical reporting under TSCA Section 8(a)(7) and Minnesota Amara's Law (Minn. Stat. § 116.943).
"""
        }
    },
    {
        "id": "benchmark_09_waterproof_enclosure",
        "name": "Outdoor Waterproof Ruggedized Protective Enclosure",
        "client": "Pacific Rugged Systems (Bellingham, WA)",
        "sector": "Industrial Enclosures & Telecommunications",
        "components": [
            ("ENC-901", "Die-Cast Aluminum Enclosure Shell", "Die-cast Al with fluoropolymer superhydrophobic powder coat (CAS 9002-84-0)", "PPG Industrial Coatings", 1, "EA", "Rev B", "TOP"),
            ("ENC-902", "Pressure Equalization Acoustic Vent", "Expanded Polytetrafluoroethylene (ePTFE, CAS 9002-84-0) membrane", "W.L. Gore & Associates", 1, "EA", "Rev 1", "ENC-901"),
            ("ENC-903", "Continuous Perimeter Weather Gasket", "Fluorosilicone sponge elastomer (CAS 63148-56-1)", "Stockwell Elastomerics", 1, "EA", "Rev A", "ENC-901"),
            ("ENC-904", "Optical Inspection Display Window", "Polycarbonate with anti-fog 6:2 FTS surfactant coating (CAS 27619-97-2)", "FSI Coating Technologies", 1, "EA", "Rev 1", "ENC-901"),
            ("ENC-905", "Stainless Compression Latches", "316 Stainless Steel passivated", "Southco Inc", 4, "EA", "Rev 2", "ENC-901"),
            ("ENC-906", "Internal Chassis Mounting Plate", "Zinc-chromate plated cold rolled steel (Hex-Chrome CAS 18540-29-9)", "PennEngineering", 1, "EA", "Rev 1", "ENC-901"),
            ("ENC-907", "Cable Entry Gland Bushing", "Neoprene synthetic rubber (Zero PFAS)", "Heyco Products", 4, "EA", "Rev 1", "ENC-901"),
        ],
        "sds_declarations": {
            "sds_gore_vent.txt": """
TECHNICAL SPECIFICATION
Product: Protective Acoustic Vent Membrane (PN: ENC-902)
Supplier: W. L. Gore & Associates
Composition:
Expanded Polytetrafluoroethylene (ePTFE, CAS 9002-84-0) microporous membrane.
Statutory Notice:
Classified as PFAS fluoropolymer. In scope for TSCA Section 8(a)(7), Minnesota Amara's Law, and WAC 173-337.
""",
            "sds_fsi_coating.txt": """
SAFETY DATA SHEET
Product: Visgard Anti-Fog Surface Coating (PN: ENC-904)
Supplier: FSI Coating Technologies
Active Ingredients:
- Polyurethane prepolymer: 25%
- Fluorinated leveling surfactant: 6:2 Fluorotelomer sulfonate (CAS 27619-97-2): 0.5-1.5%
Statutory Notice:
Contains fluorotelomer surfactant. Regulated under WAC 173-337 and TSCA 8(a)(7).
"""
        }
    },
    {
        "id": "benchmark_10_plating_finishing",
        "name": "Precision Metal Finishing & Chemical Plating Assembly",
        "client": "Puget Sound Surface Technologies (Auburn, WA)",
        "sector": "Metal Finishing & Surface Engineering",
        "components": [
            ("PLT-1001", "Hard Chrome Plating Tank Fume Suppressant", "Potassium Perfluorooctanesulfonate (PFOS, CAS 2795-39-3) & 6:2 FTS (CAS 27619-97-2)", "Atotech / MKS Instruments", 1, "GL", "Rev 4", "TOP"),
            ("PLT-1002", "Anodizing Tank Acid-Resistant Liner", "Polyvinylidene Fluoride sheet lining (PVDF, CAS 24937-79-9)", "Agru America", 1, "EA", "Rev 2", "TOP"),
            ("PLT-1003", "Plating Barrel Immersion Basket", "Polypropylene perforated mesh with PVDF ribs (CAS 24937-79-9)", "Hardwood Line Mfg", 2, "EA", "Rev 1", "TOP"),
            ("PLT-1004", "Tank Electric Immersion Heater Sheath", "Polytetrafluoroethylene (PTFE, CAS 9002-84-0) extruded jacket", "Process Technology", 2, "EA", "Rev A", "TOP"),
            ("PLT-1005", "Aerospace Bushing with Conversion Coating", "Beryllium Copper alloy CDA 172 with Hexavalent Chromium (CAS 18540-29-9)", "Asko Processing", 50, "EA", "Rev 1", "TOP"),
            ("PLT-1006", "Plating Rack Protective Insulation", "PVC Plastisol coating plasticized with Diisononyl Phthalate (DINP, CAS 28553-12-0)", "M&W Coating Solutions", 4, "EA", "Rev 1", "TOP"),
            ("PLT-1007", "Effluent Membrane Filtration Cartridge", "PTFE Microfiltration filter membrane (CAS 9002-84-0)", "Pall Corporation", 2, "EA", "Rev 2", "TOP"),
        ],
        "sds_declarations": {
            "sds_atotech_mist_suppressant.txt": """
SAFETY DATA SHEET
Product: Fumetrol 140 Plating Mist Suppressant (PN: PLT-1001)
Supplier: Atotech USA LLC
Chemical Ingredients:
- Potassium perfluorooctanesulfonate (PFOS, CAS 2795-39-3): 1.5 - 3.0 wt%
- 6:2 Fluorotelomer sulfonic acid salt (CAS 27619-97-2): 5.0 - 10.0 wt%
Strict Statutory Warning:
Contains PFOS. Strictly prohibited in consumer articles and subject to emergency phaseout under
Washington State Safer Products Act (WAC 173-337-110), EPA TSCA Section 8(a)(7), and Stockholm Convention POP.
""",
            "sds_mw_plastisol.txt": """
PRODUCT SAFETY SHEET
Product: Industrial Plating Rack Plastisol (PN: PLT-1006)
Supplier: M&W Coating Solutions
Plasticizer Content:
Contains Diisononyl phthalate (DINP, CAS 28553-12-0) at 25-35 wt%.
Notice: Restricted phthalate under WAC 173-337 and California Proposition 65.
"""
        }
    }
]


def generate_all_benchmarks():
    """Build input directories, BOMs, SDS files, and run audit pipeline across all 10 sectors."""
    print("=" * 60)
    print("STARTING 10-SECTOR INDUSTRIAL BENCHMARK SUITE GENERATION")
    print("=" * 60)

    summary_records = []

    for sector in SECTORS:
        sec_id = sector["id"]
        sec_name = sector["name"]
        client = sector["client"]
        print(f"\n[*] Processing Sector: {sec_name} ({sec_id})")

        run_dir = RUNS_DIR / sec_id
        input_dir = run_dir / "input"
        input_dir.mkdir(parents=True, exist_ok=True)

        # 1. Write client profile (all-regimes multi-screening)
        profile = {
            "client_name": client,
            "sector": sector["sector"],
            "collapse_strategy": "leaf_only",
            "jurisdiction": "all",
            "regulatory_profile": "all",
        }
        with open(input_dir / "client_profile.json", "w", encoding="utf-8") as f:
            json.dump(profile, f, indent=2)

        # 2. Write BOM CSV
        bom_path = input_dir / "bom.csv"
        with open(bom_path, "w", newline="", encoding="utf-8") as f:
            f.write("part_number,component_name,material,supplier,quantity,unit,revision,parent_part\n")
            for c in sector["components"]:
                f.write(f'"{c[0]}","{c[1]}","{c[2]}","{c[3]}",{c[4]},"{c[5]}","{c[6]}","{c[7]}"\n')

        # 3. Write synthetic SDS / declaration documents
        for sds_name, sds_text in sector["sds_declarations"].items():
            with open(input_dir / sds_name, "w", encoding="utf-8") as f:
                f.write(sds_text.strip() + "\n")

        # 4. Execute full audit pipeline with cross-jurisdictional scoring ("all")
        print(f"    Running audit pipeline across all 5 jurisdictions for {client}...")
        results = execute_audit(run_dir=run_dir, use_model=False, jurisdiction="all")

        # Check deliverables exist
        output_dir = run_dir / "output"
        pdf_path = output_dir / "board_forward_summary.pdf"
        csv_path = output_dir / "risk_register.csv"
        chase_dir = output_dir / "supplier_chase_pack"
        manifest_path = output_dir / "filing_manifest.csv"

        assert pdf_path.exists(), f"Board PDF failed to generate for {sec_id}"
        assert csv_path.exists(), f"Risk Register CSV failed to generate for {sec_id}"
        assert chase_dir.exists(), f"Chase Pack failed to generate for {sec_id}"
        assert manifest_path.exists(), f"Filing Manifest failed to generate for {sec_id}"

        print(f"    [+] Generated Board PDF ({pdf_path.stat().st_size:,} bytes)")
        print(f"    [+] Generated Risk Register ({csv_path.stat().st_size:,} bytes, {results['component_count']} components)")
        print(f"    [+] Generated Supplier Chase Pack ({len(list(chase_dir.glob('*')))} supplier folders)")
        print(f"    [+] Generated Multi-State Filing Manifests")

        summary_records.append({
            "sector_id": sec_id,
            "sector_name": sec_name,
            "client_name": client,
            "component_count": results["component_count"],
            "high_risk_count": results["risk_summary"]["high"],
            "board_pdf": str(pdf_path),
            "risk_register": str(csv_path),
            "chase_dir": str(chase_dir),
            "filing_manifest": str(manifest_path),
        })

    # Write Master Benchmark Index & Deliverable Showcase
    BENCHMARKS_DIR.mkdir(parents=True, exist_ok=True)
    index_md = BENCHMARKS_DIR / "README.md"
    with open(index_md, "w", encoding="utf-8") as f:
        f.write("# 10-Sector Industrial Benchmark Suite (50+ Client Deliverables)\n\n")
        f.write("Synthesized multi-level engineering BOMs, synthetic supplier SDS files, and audit deliverables across all 5 statutory regimes.\n\n")
        f.write("| # | Sector & Assembly | Components | High Risk Parts | Deliverables Generated |\n")
        f.write("|---|---|---|---|---|\n")
        for i, s in enumerate(summary_records, 1):
            f.write(f"| {i} | **{s['sector_name']}**<br/>_{s['client_name']}_ | {s['component_count']} | {s['high_risk_count']} | [Board PDF]({s['board_pdf']}) • [Risk Register]({s['risk_register']}) • [Chase Pack]({s['chase_dir']}) • [Manifest]({s['filing_manifest']}) |\n")

    print("\n" + "=" * 60)
    print("10-SECTOR BENCHMARK SUITE COMPLETE: 50+ DELIVERABLES GENERATED")
    print(f"Summary documented at {index_md}")
    print("=" * 60)
    return summary_records


if __name__ == "__main__":
    generate_all_benchmarks()
