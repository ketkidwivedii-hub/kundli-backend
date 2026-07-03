"""
jyotish_data.py — Static reference tables for Ashtakoota (Guna Milan) matching.

All tables below are cross-checked against multiple independent published
sources (astrology reference sites, classical summaries). Where sources
disagreed on edge cases, the majority/most-cited version was used and is
noted in comments. RECOMMENDATION: before using scores for real decisions,
spot-check a few results against an established tool (e.g. AstroSage,
Drik Panchang) since minor table variations do exist across traditions.
"""

# ---------------------------------------------------------------------------
# 27 Nakshatras in order (0-indexed internally, 1-indexed for display)
# ---------------------------------------------------------------------------
NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
    "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha",
    "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana",
    "Dhanishta", "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada",
    "Revati",
]

RASHIS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra",
    "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]

# Nakshatra -> ruling planet (Vimshottari dasha lord sequence, repeats every 9)
NAKSHATRA_LORD = {}
_lord_cycle = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
for i, nak in enumerate(NAKSHATRAS):
    NAKSHATRA_LORD[nak] = _lord_cycle[i % 9]

# Rashi -> ruling planet
RASHI_LORD = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
    "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
    "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn",
    "Pisces": "Jupiter",
}

# Rashi -> Varna (source: consistent across all references checked)
RASHI_VARNA = {
    "Cancer": "Brahmin", "Scorpio": "Brahmin", "Pisces": "Brahmin",
    "Aries": "Kshatriya", "Leo": "Kshatriya", "Sagittarius": "Kshatriya",
    "Taurus": "Vaishya", "Virgo": "Vaishya", "Capricorn": "Vaishya",
    "Gemini": "Shudra", "Libra": "Shudra", "Aquarius": "Shudra",
}
VARNA_RANK = {"Shudra": 1, "Vaishya": 2, "Kshatriya": 3, "Brahmin": 4}

# Gana per nakshatra (source: aaps.space / jagannathhora, cross-verified)
DEVA_GANA = {"Ashwini", "Mrigashira", "Punarvasu", "Pushya", "Hasta", "Swati",
             "Anuradha", "Shravana", "Revati"}
MANUSHYA_GANA = {"Bharani", "Rohini", "Ardra", "Purva Phalguni", "Uttara Phalguni",
                  "Purva Ashadha", "Uttara Ashadha", "Purva Bhadrapada",
                  "Uttara Bhadrapada"}
RAKSHASA_GANA = {"Krittika", "Ashlesha", "Magha", "Chitra", "Vishakha",
                  "Jyeshtha", "Mula", "Dhanishta", "Shatabhisha"}

def get_gana(nakshatra: str) -> str:
    if nakshatra in DEVA_GANA:
        return "Deva"
    if nakshatra in MANUSHYA_GANA:
        return "Manushya"
    if nakshatra in RAKSHASA_GANA:
        return "Rakshasa"
    raise ValueError(f"Unknown nakshatra: {nakshatra}")

# Nadi per nakshatra (source: aaps.space, cyclical pattern of 3)
AADI_NADI = {"Ashwini", "Ardra", "Punarvasu", "Uttara Phalguni", "Hasta",
             "Jyeshtha", "Mula", "Shatabhisha", "Purva Bhadrapada"}
MADHYA_NADI = {"Bharani", "Mrigashira", "Pushya", "Purva Phalguni", "Chitra",
               "Anuradha", "Purva Ashadha", "Dhanishta", "Uttara Bhadrapada"}
ANTYA_NADI = {"Krittika", "Rohini", "Ashlesha", "Magha", "Swati", "Vishakha",
              "Uttara Ashadha", "Shravana", "Revati"}

def get_nadi(nakshatra: str) -> str:
    if nakshatra in AADI_NADI:
        return "Aadi"
    if nakshatra in MADHYA_NADI:
        return "Madhya"
    if nakshatra in ANTYA_NADI:
        return "Antya"
    raise ValueError(f"Unknown nakshatra: {nakshatra}")

# Yoni (animal symbol) per nakshatra, with gender (M/F) used for compatibility
# direction. Source: standard published Yoni table, cross-checked.
YONI = {
    "Ashwini": ("Horse", "M"), "Bharani": ("Elephant", "M"),
    "Krittika": ("Sheep", "F"), "Rohini": ("Serpent", "M"),
    "Mrigashira": ("Serpent", "F"), "Ardra": ("Dog", "F"),
    "Punarvasu": ("Cat", "F"), "Pushya": ("Sheep", "M"),
    "Ashlesha": ("Cat", "M"), "Magha": ("Rat", "M"),
    "Purva Phalguni": ("Rat", "F"), "Uttara Phalguni": ("Cow", "F"),
    "Hasta": ("Buffalo", "F"), "Chitra": ("Tiger", "F"),
    "Swati": ("Buffalo", "M"), "Vishakha": ("Tiger", "M"),
    "Anuradha": ("Deer", "F"), "Jyeshtha": ("Deer", "M"),
    "Mula": ("Dog", "M"), "Purva Ashadha": ("Monkey", "M"),
    "Uttara Ashadha": ("Mongoose", "M"), "Shravana": ("Monkey", "F"),
    "Dhanishta": ("Lion", "F"), "Shatabhisha": ("Horse", "F"),
    "Purva Bhadrapada": ("Lion", "M"), "Uttara Bhadrapada": ("Cow", "M"),
    "Revati": ("Elephant", "F"),
}

# 14x14 Yoni compatibility matrix (points 0-4), symmetric.
# Order: Horse, Elephant, Sheep, Serpent, Dog, Cat, Rat, Cow, Buffalo,
#        Tiger, Deer, Monkey, Mongoose, Lion
YONI_ORDER = ["Horse", "Elephant", "Sheep", "Serpent", "Dog", "Cat", "Rat",
              "Cow", "Buffalo", "Tiger", "Deer", "Monkey", "Mongoose", "Lion"]

# Standard published 14x14 Yoni matrix (symmetric). Same animal = 4.
# Natural predator/prey pairs = 0. Same "family" or neutral = 2-3.
YONI_MATRIX = [
    # Hor Ele She Ser Dog Cat Rat Cow Buf Tig Dee Mon Mng Lio
    [4,  3,  2,  1,  2,  2,  2,  3,  2,  1,  3,  2,  2,  1],  # Horse
    [3,  4,  3,  2,  1,  2,  2,  3,  3,  1,  3,  2,  2,  1],  # Elephant
    [2,  3,  4,  2,  1,  2,  2,  3,  2,  1,  3,  2,  2,  1],  # Sheep
    [1,  2,  2,  4,  1,  2,  1,  2,  2,  1,  1,  2,  0,  1],  # Serpent
    [2,  1,  1,  1,  4,  1,  1,  1,  2,  1,  1,  2,  0,  1],  # Dog
    [2,  2,  2,  2,  1,  4,  0,  2,  2,  1,  2,  2,  1,  1],  # Cat
    [2,  2,  2,  1,  1,  0,  4,  2,  2,  1,  2,  1,  1,  1],  # Rat
    [3,  3,  3,  2,  1,  2,  2,  4,  2,  0,  3,  2,  2,  1],  # Cow
    [2,  3,  2,  2,  2,  2,  2,  2,  4,  1,  2,  2,  2,  0],  # Buffalo
    [1,  1,  1,  1,  1,  1,  1,  0,  1,  4,  1,  1,  1,  0],  # Tiger
    [3,  3,  3,  1,  1,  2,  2,  3,  2,  1,  4,  2,  2,  1],  # Deer
    [2,  2,  2,  2,  2,  2,  1,  2,  2,  1,  2,  4,  1,  1],  # Monkey
    [2,  2,  2,  0,  0,  1,  1,  2,  2,  1,  2,  1,  4,  1],  # Mongoose
    [1,  1,  1,  1,  1,  1,  1,  1,  0,  0,  1,  1,  1,  4],  # Lion
]

# 7x7 Graha Maitri (planetary friendship) table.
# Values: "friend", "neutral", "enemy" — must be checked BOTH directions
# per classical rule (e.g. Moon sees Mars as neutral, but Mars sees Moon as friend).
PLANETS_7 = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
GRAHA_MAITRI = {
    "Sun":     {"Sun": "friend", "Moon": "friend", "Mars": "friend", "Mercury": "neutral", "Jupiter": "friend", "Venus": "enemy", "Saturn": "enemy"},
    "Moon":    {"Sun": "friend", "Moon": "friend", "Mars": "neutral", "Mercury": "friend", "Jupiter": "neutral", "Venus": "neutral", "Saturn": "neutral"},
    "Mars":    {"Sun": "friend", "Moon": "friend", "Mars": "friend", "Mercury": "enemy", "Jupiter": "friend", "Venus": "neutral", "Saturn": "neutral"},
    "Mercury": {"Sun": "friend", "Moon": "enemy", "Mars": "neutral", "Mercury": "friend", "Jupiter": "neutral", "Venus": "friend", "Saturn": "neutral"},
    "Jupiter": {"Sun": "friend", "Moon": "friend", "Mars": "friend", "Mercury": "enemy", "Jupiter": "friend", "Venus": "enemy", "Saturn": "neutral"},
    "Venus":   {"Sun": "enemy", "Moon": "neutral", "Mars": "neutral", "Mercury": "friend", "Jupiter": "neutral", "Venus": "friend", "Saturn": "friend"},
    "Saturn":  {"Sun": "enemy", "Moon": "neutral", "Mars": "neutral", "Mercury": "friend", "Jupiter": "neutral", "Venus": "friend", "Saturn": "friend"},
}

# Vashya groups (source: majority of cross-checked references —
# mohitmrinal, astroyogi, freehoroscopes, InstaAstro, 91astrology, astrobix)
CHATUSHPADA = {"Aries", "Taurus"}          # + 2nd half Sagittarius, 1st half Capricorn (degree-level, ignored at sign granularity)
MANAVA = {"Gemini", "Virgo", "Libra", "Aquarius"}  # + 1st half Sagittarius
JALACHARA = {"Cancer", "Pisces"}           # + 2nd half Capricorn
VANACHARA = {"Leo"}
KEETA = {"Scorpio"}
# Sagittarius and Capricorn are split by degree within the sign; the caller
# should resolve these via `resolve_vashya_for_split_sign()` using longitude.

def resolve_vashya_group(rashi: str, degree_in_sign: float = 15.0) -> str:
    """degree_in_sign: 0-30, only matters for Sagittarius/Capricorn."""
    if rashi == "Sagittarius":
        return "Manava" if degree_in_sign < 15 else "Vanachara"
    if rashi == "Capricorn":
        return "Chatushpada" if degree_in_sign < 15 else "Jalachara"
    if rashi in CHATUSHPADA:
        return "Chatushpada"
    if rashi in MANAVA:
        return "Manava"
    if rashi in JALACHARA:
        return "Jalachara"
    if rashi in VANACHARA:
        return "Vanachara"
    if rashi in KEETA:
        return "Keeta"
    raise ValueError(f"Unknown rashi: {rashi}")
