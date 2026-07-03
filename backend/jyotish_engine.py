"""
jyotish_engine.py — Deterministic Ashtakoota (Guna Milan) compatibility engine.

Pipeline:
  1. DOB + time + place -> UTC datetime -> Julian Day
  2. Julian Day -> sidereal (Lahiri ayanamsa) Moon longitude via Swiss Ephemeris
  3. Moon longitude -> Rashi (moon sign) + Nakshatra + Pada
  4. Compare Profile A vs Profile B across all 8 kootas
  5. Apply documented dosha-cancellation rules
  6. Return itemized score out of 36 + final status

No score is fabricated: every koota below is computed from the two Moon
positions using the published Ashtakoota rules (verified against multiple
independent astrology references — see jyotish_data.py header).
"""

from dataclasses import dataclass, field
from datetime import datetime
import swisseph as swe

from jyotish_data import (
    NAKSHATRAS, RASHIS, NAKSHATRA_LORD, RASHI_LORD, RASHI_VARNA, VARNA_RANK,
    get_gana, get_nadi, YONI, YONI_ORDER, YONI_MATRIX, GRAHA_MAITRI,
    resolve_vashya_group,
)

swe.set_sid_mode(swe.SIDM_LAHIRI)  # Lahiri (Chitrapaksha) ayanamsa — the
                                    # standard for North Indian Vedic matching


@dataclass
class BirthProfile:
    name: str
    dob: str          # "YYYY-MM-DD"
    tob: str           # "HH:MM" 24-hour, local time at birthplace
    utc_offset_hours: float  # e.g. 5.5 for India
    latitude: float
    longitude: float

    moon_longitude: float = field(default=None, init=False)
    rashi: str = field(default=None, init=False)
    nakshatra: str = field(default=None, init=False)
    pada: int = field(default=None, init=False)
    degree_in_sign: float = field(default=None, init=False)


def compute_moon_position(profile: BirthProfile) -> None:
    """Populates moon_longitude, rashi, nakshatra, pada on the profile in place."""
    y, m, d = map(int, profile.dob.split("-"))
    hh, mm = map(int, profile.tob.split(":"))
    local_hours = hh + mm / 60.0
    utc_hours = local_hours - profile.utc_offset_hours

    jd_ut = swe.julday(y, m, d, utc_hours)

    # Sidereal (Lahiri) Moon longitude
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL
    (lon, lat, dist, *_rest), _ret = swe.calc_ut(jd_ut, swe.MOON, flags)

    lon = lon % 360.0
    profile.moon_longitude = lon

    rashi_idx = int(lon // 30)
    profile.rashi = RASHIS[rashi_idx]
    profile.degree_in_sign = lon - rashi_idx * 30

    nak_span = 360.0 / 27  # 13°20'
    nak_idx = int(lon // nak_span)
    profile.nakshatra = NAKSHATRAS[nak_idx]

    pos_in_nak = lon - nak_idx * nak_span
    pada_span = nak_span / 4
    profile.pada = int(pos_in_nak // pada_span) + 1  # 1-4


# ---------------------------------------------------------------------------
# Individual kuta (factor) calculators
# Each returns (points_awarded, max_points, explanation_string)
# ---------------------------------------------------------------------------

def koota_varna(a: BirthProfile, b: BirthProfile):
    """1 point. Groom's varna must be >= bride's varna. a=groom, b=bride by convention."""
    va, vb = RASHI_VARNA[a.rashi], RASHI_VARNA[b.rashi]
    ok = VARNA_RANK[va] >= VARNA_RANK[vb]
    pts = 1 if ok else 0
    return pts, 1, f"Groom Varna={va}, Bride Varna={vb} -> {'OK' if ok else 'Bride varna higher'}"


def koota_vashya(a: BirthProfile, b: BirthProfile):
    """2 points. Based on Vashya group of each Moon sign."""
    ga = resolve_vashya_group(a.rashi, a.degree_in_sign)
    gb = resolve_vashya_group(b.rashi, b.degree_in_sign)

    if ga == gb:
        pts = 2.0
    else:
        # asymmetric "controls" and "food" relationships (mohitmrinal.com rules)
        controls = {
            "Vanachara": {"Chatushpada", "Manava", "Jalachara"},
            "Manava": {"Chatushpada", "Jalachara", "Keeta"},
        }
        food = {
            ("Manava", "Jalachara"): True,   # Jalachara is food of Manava
            ("Vanachara", "Chatushpada"): True,  # Chatushpada is food of Vanachara
        }
        one_controls_other = (
            (ga in controls and gb in controls[ga]) or
            (gb in controls and ga in controls[gb])
        )
        is_food_pair = (ga, gb) in food or (gb, ga) in food
        if is_food_pair:
            pts = 0.5
        elif one_controls_other:
            pts = 1.0
        else:
            pts = 0.0
    return pts, 2, f"Groom Vashya={ga}, Bride Vashya={gb}"


def koota_tara(a: BirthProfile, b: BirthProfile):
    """3 points. Count nakshatra distance both directions, mod 9; remainder 3,5,7 = malefic."""
    idx_a = NAKSHATRAS.index(a.nakshatra)
    idx_b = NAKSHATRAS.index(b.nakshatra)

    def count(from_idx, to_idx):
        # inclusive count from 'from' nakshatra to 'to' nakshatra
        diff = (to_idx - from_idx) % 27
        return diff + 1

    r1 = count(idx_a, idx_b) % 9
    r2 = count(idx_b, idx_a) % 9
    r1 = 9 if r1 == 0 else r1
    r2 = 9 if r2 == 0 else r2

    bad = {3, 5, 7}
    p1 = 0 if r1 in bad else 1.5
    p2 = 0 if r2 in bad else 1.5
    total = p1 + p2
    return total, 3, f"Groom->Bride tara remainder={r1}, Bride->Groom remainder={r2}"


def koota_yoni(a: BirthProfile, b: BirthProfile):
    """4 points. Animal-symbol compatibility via 14x14 matrix (0-4 raw, scaled to /4)."""
    animal_a, _ = YONI[a.nakshatra]
    animal_b, _ = YONI[b.nakshatra]
    i, j = YONI_ORDER.index(animal_a), YONI_ORDER.index(animal_b)
    raw = YONI_MATRIX[i][j]  # already 0-4
    return float(raw), 4, f"Groom Yoni={animal_a}, Bride Yoni={animal_b} -> matrix value {raw}"


def koota_graha_maitri(a: BirthProfile, b: BirthProfile):
    """5 points. Friendship between Moon-sign lords, checked both directions."""
    lord_a = RASHI_LORD[a.rashi]
    lord_b = RASHI_LORD[b.rashi]

    if lord_a == lord_b:
        return 5.0, 5, f"Same Rashi Lord ({lord_a}) -> full points"

    rel_ab = GRAHA_MAITRI[lord_a][lord_b]
    rel_ba = GRAHA_MAITRI[lord_b][lord_a]

    # Steve Hora / classical rule: both friend/same=5, friend+neutral=4,
    # both neutral=3, neutral+enemy=1, both enemy=0
    scale = {("friend", "friend"): 5, ("friend", "neutral"): 4, ("neutral", "friend"): 4,
             ("neutral", "neutral"): 3, ("friend", "enemy"): 1, ("enemy", "friend"): 1,
             ("neutral", "enemy"): 1, ("enemy", "neutral"): 1, ("enemy", "enemy"): 0}
    pts = scale[(rel_ab, rel_ba)]
    return float(pts), 5, f"Lords {lord_a}/{lord_b}: {rel_ab}/{rel_ba}"


def koota_gana(a: BirthProfile, b: BirthProfile):
    """6 points. Deva/Manushya/Rakshasa temperament group."""
    ga, gb = get_gana(a.nakshatra), get_gana(b.nakshatra)
    table = {
        frozenset(["Deva"]): 6, frozenset(["Manushya"]): 6, frozenset(["Rakshasa"]): 6,
        frozenset(["Deva", "Manushya"]): 5,
        frozenset(["Manushya", "Rakshasa"]): 1,
        frozenset(["Deva", "Rakshasa"]): 0,
    }
    pts = table[frozenset([ga, gb])]
    return float(pts), 6, f"Groom Gana={ga}, Bride Gana={gb}"


def koota_bhakoot(a: BirthProfile, b: BirthProfile):
    """7 points. Based on Rashi (sign) distance both ways. 6/8 and 2/12 = dosha."""
    idx_a = RASHIS.index(a.rashi)
    idx_b = RASHIS.index(b.rashi)
    dist_ab = ((idx_b - idx_a) % 12) + 1  # 1-12
    dist_ba = ((idx_a - idx_b) % 12) + 1

    dosha_distances = {2, 6, 8, 12}
    has_dosha = dist_ab in dosha_distances or dist_ba in dosha_distances

    if not has_dosha:
        return 7.0, 7, f"Sign distance {dist_ab}/{dist_ba} -> no Bhakoot dosha"

    # Cancellation: same rashi lord cancels Bhakoot dosha
    if RASHI_LORD[a.rashi] == RASHI_LORD[b.rashi]:
        return 7.0, 7, f"Sign distance {dist_ab}/{dist_ba} is dosha, but same Rashi Lord cancels it"

    return 0.0, 7, f"Sign distance {dist_ab}/{dist_ba} -> Bhakoot Dosha (uncancelled)"


def koota_nadi(a: BirthProfile, b: BirthProfile):
    """8 points. Same Nadi = dosha unless cancelled by same-rashi-diff-nakshatra,
    same-nakshatra-diff-rashi, same-nakshatra-diff-pada, or same rashi lord."""
    nadi_a, nadi_b = get_nadi(a.nakshatra), get_nadi(b.nakshatra)

    if nadi_a != nadi_b:
        return 8.0, 8, f"Groom Nadi={nadi_a}, Bride Nadi={nadi_b} -> different, full points"

    # Same Nadi -> check cancellation conditions
    same_rashi = a.rashi == b.rashi
    same_nakshatra = a.nakshatra == b.nakshatra
    same_pada = a.pada == b.pada
    same_lord = RASHI_LORD[a.rashi] == RASHI_LORD[b.rashi]

    if same_rashi and not same_nakshatra:
        return 8.0, 8, f"Same Nadi ({nadi_a}) but same Rashi + different Nakshatra -> cancelled"
    if same_nakshatra and not same_rashi:
        return 8.0, 8, f"Same Nadi ({nadi_a}) but same Nakshatra + different Rashi -> cancelled"
    if same_nakshatra and not same_pada:
        return 8.0, 8, f"Same Nadi ({nadi_a}) but same Nakshatra + different Pada -> cancelled"
    if same_lord and not same_rashi:
        return 8.0, 8, f"Same Nadi ({nadi_a}) but Rashi Lords match -> cancelled"

    return 0.0, 8, f"Same Nadi ({nadi_a}), Nadi Dosha NOT cancelled -> most serious dosha"


KOOTA_FUNCS = [
    ("Varna", koota_varna),
    ("Vashya", koota_vashya),
    ("Tara", koota_tara),
    ("Yoni", koota_yoni),
    ("Graha Maitri", koota_graha_maitri),
    ("Gana", koota_gana),
    ("Bhakoot", koota_bhakoot),
    ("Nadi", koota_nadi),
]


@dataclass
class MatchResult:
    total_score: float
    max_score: int
    status: str
    breakdown: list
    profile_a_summary: dict
    profile_b_summary: dict


def calculate_ashtakoota(groom: BirthProfile, bride: BirthProfile) -> MatchResult:
    """groom = Profile A, bride = Profile B (Varna direction matters)."""
    compute_moon_position(groom)
    compute_moon_position(bride)

    breakdown = []
    total = 0.0
    max_total = 0
    for name, fn in KOOTA_FUNCS:
        pts, mx, note = fn(groom, bride)
        breakdown.append({"koota": name, "points": pts, "max": mx, "note": note})
        total += pts
        max_total += mx

    if total < 18:
        status = "MATCH_REJECTED"
    elif total <= 24:
        status = "MATCH_AVERAGE_CONDITIONAL"
    else:
        status = "MATCH_OPTIMAL"

    def summary(p: BirthProfile):
        return {
            "name": p.name, "moon_longitude": round(p.moon_longitude, 4),
            "rashi": p.rashi, "nakshatra": p.nakshatra, "pada": p.pada,
        }

    return MatchResult(
        total_score=total, max_score=max_total, status=status,
        breakdown=breakdown,
        profile_a_summary=summary(groom), profile_b_summary=summary(bride),
    )


if __name__ == "__main__":
    # Profile owner (Ket) as stored profile
    owner = BirthProfile(
        name="Profile Owner", dob="1999-04-15", tob="13:45",
        utc_offset_hours=5.5, latitude=19.4550, longitude=72.8112,  # Virar, Maharashtra
    )
    # Example prospect for smoke-testing
    prospect = BirthProfile(
        name="Prospect", dob="1998-01-12", tob="04:30",
        utc_offset_hours=5.5, latitude=18.5204, longitude=73.8567,  # Pune
    )

    result = calculate_ashtakoota(prospect, owner)  # prospect as "groom" slot, owner as "bride" slot — direction configurable by caller
    print(f"Profile A: {result.profile_a_summary}")
    print(f"Profile B: {result.profile_b_summary}")
    print()
    for row in result.breakdown:
        print(f"{row['koota']:15s} {row['points']:>4}/{row['max']:<3}  {row['note']}")
    print()
    print(f"TOTAL: {result.total_score}/{result.max_score}  -> {result.status}")
