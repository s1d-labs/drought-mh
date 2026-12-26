"""The 36 districts of Maharashtra (today's names), old names and spellings. Used by every get_*.py script."""
import re

# today's name: other spellings seen in the sources (letters only, lower case, no spaces)
DISTRICTS = {
    "Ahilyanagar": ["ahmednagar", "ahmadnagar", "ahilyanagar", "ahilyadevinagar", "ahmednagr", "nagar"],
    "Akola": ["akola"],
    "Amravati": ["amravati", "amaravati", "amrawati"],
    "Chhatrapati Sambhajinagar": ["chhatrapatisambhajinagar", "aurangabad", "chhsambhajinagar", "sambhajinagar",
                                  "chhatrapatisambajinagar", "chatrapatisambhajinagar", "chhatrapati"],
    "Beed": ["beed", "bid"],
    "Bhandara": ["bhandara"],
    "Buldhana": ["buldhana", "buldana", "buldhanna"],
    "Chandrapur": ["chandrapur", "chandrapurr"],
    "Dhule": ["dhule", "dhulia"],
    "Gadchiroli": ["gadchiroli", "gadchirolli"],
    "Gondia": ["gondia", "gondiya"],
    "Hingoli": ["hingoli"],
    "Jalgaon": ["jalgaon"],
    "Jalna": ["jalna"],
    "Kolhapur": ["kolhapur"],
    "Latur": ["latur"],
    "Mumbai City": ["mumbai", "mumbaicity", "mumbaicitydistrict", "mumbaitown"],
    "Mumbai Suburban": ["mumbaisuburban", "mumbaisub", "mumbaisuburb", "suburbanmumbai", "mumbaisuburbs"],
    "Nagpur": ["nagpur"],
    "Nanded": ["nanded"],
    "Nandurbar": ["nandurbar"],
    "Nashik": ["nashik", "nasik"],
    "Dharashiv": ["dharashiv", "osmanabad", "dharashive"],
    "Palghar": ["palghar"],
    "Parbhani": ["parbhani"],
    "Pune": ["pune"],
    "Raigad": ["raigad", "raigarh"],
    "Ratnagiri": ["ratnagiri"],
    "Sangli": ["sangli"],
    "Satara": ["satara"],
    "Sindhudurg": ["sindhudurg"],
    "Solapur": ["solapur", "sholapur"],
    "Thane": ["thane", "thana"],
    "Wardha": ["wardha"],
    "Washim": ["washim"],
    "Yavatmal": ["yavatmal", "yeotmal"],
}
assert len(DISTRICTS) == 36
_LOOKUP = {a: d for d, al in DISTRICTS.items() for a in al}
OLD_NAMES = {"Ahilyanagar": "Ahmednagar", "Chhatrapati Sambhajinagar": "Aurangabad", "Dharashiv": "Osmanabad"}


def squash(s):
    return re.sub(r"[^a-z]", "", s.lower())


def district_of(name):
    """Today's district name for a name or spelling, or None. 'nagar' alone is not accepted."""
    k = squash(name)
    if k in ("nagar", "chhatrapati"): return None
    if k.startswith(("chhatrapatisamb", "chhsamb", "chatrapatisamb")): return "Chhatrapati Sambhajinagar"  # name cut in the table
    return _LOOKUP.get(k)


if __name__ == "__main__":
    assert district_of("AHMEDNAGAR") == "Ahilyanagar" and district_of("Aurangabad") == "Chhatrapati Sambhajinagar"
    assert district_of("Osmanabad") == "Dharashiv" and district_of("Delhi") is None and district_of("Mumbai") == "Mumbai City"
    print("ok", len(DISTRICTS))
