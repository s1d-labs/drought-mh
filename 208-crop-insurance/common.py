"""Shared helpers for the card 208 scripts (crop insurance, Maharashtra)."""
import csv, re, os

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
os.makedirs(RAW, exist_ok=True)
csv.field_size_limit(10**9)

# today's names of the 36 districts, with the old and the spelling variants that Parliament answers use
DISTRICTS = {
    "Ahilyanagar": ["ahmednagar", "ahilyanagar", "ahmadnagar"],
    "Akola": ["akola"], "Amravati": ["amravati", "amaravati", "amravari"],
    "Chhatrapati Sambhajinagar": ["aurangabad", "chhatrapati sambhajinagar", "sambhajinagar", "chhatrapati"],
    "Beed": ["beed", "bid"], "Bhandara": ["bhandara"], "Buldhana": ["buldhana", "buldana"],
    "Chandrapur": ["chandrapur", "chanbdrapur"], "Dhule": ["dhule"], "Gadchiroli": ["gadchiroli"],
    "Gondia": ["gondia", "gondiya"], "Hingoli": ["hingoli"], "Jalgaon": ["jalgaon"], "Jalna": ["jalna"],
    "Kolhapur": ["kolhapur"], "Latur": ["latur"], "Mumbai City": ["mumbai city"],
    "Mumbai Suburban": ["mumbai suburban"], "Nagpur": ["nagpur"], "Nanded": ["nanded"],
    "Nandurbar": ["nandurbar"], "Nashik": ["nashik", "nasik"],
    "Dharashiv": ["osmanabad", "dharashiv"], "Palghar": ["palghar"], "Parbhani": ["parbhani"],
    "Pune": ["pune"], "Raigad": ["raigad", "raigarh"], "Ratnagiri": ["ratnagiri"], "Sangli": ["sangli"],
    "Satara": ["satara"], "Sindhudurg": ["sindhudurg"], "Solapur": ["solapur"], "Thane": ["thane"],
    "Wardha": ["wardha"], "Washim": ["washim"], "Yavatmal": ["yavatmal"],
}
assert len(DISTRICTS) == 36
ALIAS = {a: d for d, al in DISTRICTS.items() for a in al}


def district(name):
    """Today's district name, or None when the text is not one of the 36."""
    return ALIAS.get(re.sub(r"[^a-z ]", "", name.lower()).strip())


def num(s):
    """'1,23,456.7' -> 123456.7 ; '-' or text -> None. Indian digit grouping is read right."""
    s = str(s).replace(",", "").replace("*", "").strip()
    if re.fullmatch(r"-?\d+(\.\d+)?([eE][+-]?\d+)?", s):
        return float(s)
    return None


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


QUESTIONS = os.path.join(HERE, "in", "questions-maharashtra.tsv")

FIELDS_D = ["district", "year", "season", "scheme", "item", "value", "unit", "value_base", "question_id",
            "source_url", "source_date", "other_values", "flag"]
FIELDS_S = [f for f in FIELDS_D if f != "district"]

# unit -> factor to the base unit (rupees, hectares, farmers)
FACTOR = {"thousand_number": 1e3, "rs": 1, "rs_lakh": 1e5, "rs_crore": 1e7, "ha": 1, "lakh_ha": 1e5, "number": 1, "lakh_number": 1e5}
