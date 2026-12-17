"""Project settings: medicine list, event list, thresholds, paths.

Case study: immune checkpoint inhibitors (cancer immunotherapy).
The eight events are immune-related. They belong to the drug mechanism,
not to the cancer, so the disease itself cannot create the signal.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw" / "openfda"
PROC_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports"

API_URL = "https://api.fda.gov/drug/event.json"
REQUEST_PAUSE = 0.30  # seconds between calls (API limit is 240 calls per minute)

# Study period. Ipilimumab was approved in 2011, so start after that.
PERIOD_START = "20150101"
PERIOD_END = "20261231"

# Generic name plus brand names. Brand names change by country and by year,
# so the generic name is the stable key and the brand names are also searched.
DRUGS = {
    "ipilimumab": ["YERVOY"],
    "nivolumab": ["OPDIVO"],
    "pembrolizumab": ["KEYTRUDA"],
    "atezolizumab": ["TECENTRIQ"],
    "durvalumab": ["IMFINZI"],
    "avelumab": ["BAVENCIO"],
    "cemiplimab": ["LIBTAYO"],
}

# Eight immune-related events. Each event is a set of MedDRA preferred terms
# (the exact reaction terms stored in FAERS).
EVENTS = {
    "Rash": [
        "RASH", "RASH MACULO-PAPULAR", "RASH ERYTHEMATOUS", "RASH PRURITIC",
        "RASH GENERALISED", "DERMATITIS", "DERMATITIS ACNEIFORM", "ERYTHEMA",
    ],
    "Colitis": [
        "COLITIS", "COLITIS ULCERATIVE", "ENTEROCOLITIS",
        "COLITIS MICROSCOPIC", "IMMUNE-MEDIATED ENTEROCOLITIS",
    ],
    "Pneumonitis": [
        "PNEUMONITIS", "INTERSTITIAL LUNG DISEASE", "LUNG INFILTRATION",
        "IMMUNE-MEDIATED PNEUMONITIS",
    ],
    "Thyroid problems": [
        "HYPOTHYROIDISM", "HYPERTHYROIDISM", "THYROIDITIS",
        "AUTOIMMUNE THYROIDITIS", "THYROID DISORDER",
        "BLOOD THYROID STIMULATING HORMONE INCREASED",
    ],
    "Liver injury": [
        "HEPATITIS", "AUTOIMMUNE HEPATITIS", "HEPATOTOXICITY",
        "LIVER INJURY", "DRUG-INDUCED LIVER INJURY", "HEPATIC FAILURE",
        "ALANINE AMINOTRANSFERASE INCREASED",
        "ASPARTATE AMINOTRANSFERASE INCREASED",
    ],
    "Hypophysitis": [
        "HYPOPHYSITIS", "LYMPHOCYTIC HYPOPHYSITIS", "HYPOPITUITARISM",
    ],
    "Adrenal insufficiency": [
        "ADRENAL INSUFFICIENCY", "ADRENOCORTICAL INSUFFICIENCY",
        "ADDISON'S DISEASE", "SECONDARY ADRENOCORTICAL INSUFFICIENCY",
    ],
    "New-onset diabetes": [
        "TYPE 1 DIABETES MELLITUS", "DIABETIC KETOACIDOSIS", "KETOACIDOSIS",
        "DIABETES MELLITUS", "LATENT AUTOIMMUNE DIABETES IN ADULTS",
    ],
}

# Terms from the cancer itself. They are counted so the report can show that
# disease progression is not scored as a drug signal.
PROGRESSION_TERMS = [
    "DISEASE PROGRESSION", "MALIGNANT NEOPLASM PROGRESSION", "METASTASES TO LUNG",
    "TUMOUR LYSIS SYNDROME",
]

# Years used in the trend view.
YEARS = list(range(2015, 2027))

# Every counting rule, with the defect it removes. Shown in the dashboard.
RULES = [
    ("Period", "2015-01-01 to 2026-12-31", "Same window in both groups"),
    ("Suspect drug", "Checkpoint inhibitor listed as suspect", "Reduces co-medication bias"),
    ("Drug names", "Generic and brand names searched", "Free-text drug spelling"),
    ("Comparison group", "All other eligible reports", "Stops hand-picked groups inflating ratios"),
    ("Population", "Same period in both groups", "Stops two different populations"),
    ("Event terms", "Fixed MedDRA term list per event", "One event counted under one name"),
    ("Counting", "One report counts once per pair", "Repeated mentions counted once"),
    ("Flag", "a >= 5, PRR >= 2, CI lower > 1", "Unstable ratios from tiny counts"),
]

# Flag rule: project choices, not regulatory standards.
MIN_CASES = 5
MIN_PRR = 2.0
MIN_CI_LOWER = 1.0

AGE_GROUPS = {
    "0-17": (0, 17),
    "18-44": (18, 44),
    "45-64": (45, 64),
    "65-74": (65, 74),
    "75+": (75, 120),
}
