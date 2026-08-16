"""
norms_data.py — Taekwondo battery reference values (ONLY data we actually have).

Scale: every scored test is expressed as "% of reference" (direction-aware),
where the reference is the best available value for the athlete's sex/age and is
labelled by type:
    elite      -> Pion et al. (2019), age-graded elite TKD reference (12-17)
    category   -> Formalioni et al. (2020), competitive-category TKD reference
    adult TKD  -> adult TKD reference (Kim & Nam 2021 / Formalioni / Markovic)
    general    -> general-population reference, not TKD-specific (ACSM; youth
                  pending Santos et al. 2014) — flagged as such
    criterion  -> Hottenrott & Hoos (2013) threshold
    placeholder / context -> not validated / not scored

TKD-specificity is no longer required: where a TKD norm exists it remains the PRIMARY
scoring reference, and general-population data (peer-reviewed where possible) is added
ALONGSIDE it for context/comparison, not as a silent replacement. Where no TKD norm
exists, the general-population reference is used for scoring directly, clearly labelled.
Squats remain an unresolved, explicitly documented gap at every population level
(see NORMS["squats_60"]["source"] for the full due-diligence trail); a non-peer-reviewed
placeholder is used only so the tool still produces feedback, distinctly flagged (⚠)
from every peer-reviewed value in this file.
"""

# (Male, Female) unless noted. None = no value available for that sex.
NORMS = {
    # ---- age-graded elite reference, Pion et al. (2019), ages 12-17 ----
    "vertical_jump": {
        "label": "Vertical jump (wall method ≈ CMJ)", "dimension": "Explosive strength",
        "unit": "cm", "direction": "higher", "basis": "elite (age-graded 12-17)",
        "source": "Pion et al. (2019), PLOS ONE — elite taekwondo reference",
        "lookup": "age",
        "by_age": {12:(30.94,28.73),13:(31.11,31.97),14:(35.87,30.68),
                   15:(43.14,32.16),16:(40.43,32.83),17:(42.98,32.93)},
    },
    "sit_reach": {
        "label": "Sit-and-reach", "dimension": "Flexibility",
        "unit": "cm", "direction": "higher", "basis": "AGE-GRADED youth general-population reference (EXACT protocol match) + TKD elite overlay",
        "source": "PRIMARY: Tomkinson et al. (2018), Br J Sports Med 52(22):1445-1456, doi: 10.1136/bjsports-2017-098253 "
                  "-- Eurofit meta-analysis, 464,807 performances, ages 9-17, 27 countries. Box convention: "
                  "a score of 15 cm corresponds to reaching the toes -- match this to your protocol's zero-point. "
                  "ELITE TKD OVERLAY: Pion et al. (2019), elite taekwondo reference, ages 12-17.",
        "lookup": "age_full_de",
        "by_age_mean": {9:(16.0,18.6),10:(16.1,19.2),11:(16.1,20.1),12:(16.1,21.4),13:(16.5,23.1),
                        14:(18.0,24.5),15:(20.3,25.4),16:(21.4,25.9),17:(22.6,26.1)},
        "tkd_elite_overlay": {12:(25.13,28.23),13:(23.75,31.21),14:(25.82,32.93),
                              15:(28.04,34.21),16:(27.00,33.65),17:(31.27,33.34)},
        "note": "Primary reference is now the real Eurofit P50 (general youth population); Pion elite TKD values "
                "kept as a separate overlay (% of elite target), not blended into the primary percentile. "
                "CRITICAL: match your box zero-point to the 15 cm-at-toes convention or values are not comparable.",
    },

    # ---- competitive-category reference, Formalioni et al. (2020) ----
    "yoyo_vo2max": {
        "label": "Yo-Yo IR1 → VO₂max", "dimension": "Endurance",
        "unit": "ml/kg/min", "direction": "higher", "basis": "TKD category reference + general youth VO2max context",
        "source": "PRIMARY (TKD): Formalioni et al. (2020) — IR1-derived VO₂max (graduate). "
                  "VO₂max = distance(m)*0.0084 + 36.4. Do NOT mix with treadmill VO₂max. "
                  "GENERAL REFERENCE (added alongside): meta-analysis, Nutrition Metabolism & Cardiovascular "
                  "Diseases (2025), n=20,780 children/adolescents across 14 studies — age/sex-specific VO2max "
                  "thresholds. VO2max is a standardised physiological unit (ml/kg/min) regardless of which test "
                  "protocol produced it, so this is a legitimate general comparison unlike raw test scores.",
        "lookup": "category",
        "by_category": {(10,14):(41.19,38.92), (15,17):(41.49,38.08), (18,120):(41.66,37.40)},
        # General youth reference — NOTE: these are cardiometabolic-risk DIAGNOSTIC THRESHOLDS, not
        # average/percentile values, so they answer "healthy or not" rather than "how good". (Male, Female):
        "general_reference_context": {
            "<13": (43.2, 41.9),
            ">=13": (40.0, 38.5),
        },
        "note": "General VO2max reference is a HEALTH-RISK cutoff (elevated cardiometabolic risk threshold), "
                "not a performance percentile — use only as a 'healthy aerobic fitness' floor for context, "
                "not as a substitute for the TKD category reference used for actual scoring.",
    },

    # ---- adult TKD references (flag as adult; not age-graded) ----
    "broad_jump": {
        "label": "Standing broad jump", "dimension": "Explosive strength",
        "unit": "cm", "direction": "higher", "basis": "AGE-GRADED youth general-population reference (EXACT protocol match)",
        "source": "PRIMARY: Tomkinson et al. (2018), Br J Sports Med 52(22):1445-1456, doi: 10.1136/bjsports-2017-098253 "
                  "-- Eurofit meta-analysis, 464,900 performances, ages 9-17, 29 countries. Verified directly from "
                  "the source paper's table text (supersedes an earlier figure attributed to a 2023 update that "
                  "was sourced only via a web-fetch summary and could not be independently verified to this "
                  "standard). Protocol: feet shoulder-width apart, arm swing, knee bend, two-foot landing, "
                  "distance to nearest heel -- exact match to this battery's protocol. ADULT TKD CONTEXT: "
                  "Kim & Nam (2021), adult Korean TKD (M 242.97 / F 192.47 cm).",
        "lookup": "age_full",
        # P5/P10/P20/P30/P40/P50/P60/P70/P80/P90/P95, Male then Female, by age -- Tomkinson et al. (2018) Table 4,
        # verified directly against the source table text:
        "youth_percentiles_full": {
            9:  {"M":(100.5,107.9,116.8,123.2,128.7,133.8,138.9,144.3,150.7,159.5,166.8),
                 "F":(91.2,98.4,107.1,113.4,118.9,123.9,129.0,134.5,140.8,149.7,157.1)},
            10: {"M":(107.6,115.3,124.6,131.3,137.0,142.4,147.7,153.4,160.1,169.3,176.9),
                 "F":(98.5,105.9,114.9,121.4,127.0,132.3,137.5,143.2,149.8,159.0,166.6)},
            11: {"M":(115.4,123.5,133.3,140.3,146.3,151.9,157.5,163.5,170.5,180.2,188.2),
                 "F":(105.6,113.3,122.6,129.4,135.2,140.6,146.0,151.9,158.7,168.2,176.1)},
            12: {"M":(122.5,131.0,141.2,148.5,154.8,160.7,166.5,172.8,180.1,190.3,198.6),
                 "F":(111.1,119.0,128.6,135.6,141.6,147.1,152.7,158.7,165.8,175.6,183.7)},
            13: {"M":(129.7,138.5,149.3,157.0,163.6,169.7,175.9,182.5,190.2,200.9,209.7),
                 "F":(113.9,121.9,131.6,138.7,144.8,150.4,156.1,162.2,169.3,179.3,187.5)},
            14: {"M":(138.7,148.1,159.6,167.8,174.8,181.4,188.0,195.0,203.2,214.6,223.9),
                 "F":(115.6,123.7,133.6,140.7,146.8,152.5,158.3,164.4,171.6,181.7,190.0)},
            15: {"M":(147.8,157.8,169.8,178.5,186.0,192.9,199.8,207.2,215.9,227.9,237.8),
                 "F":(116.8,124.9,134.8,142.0,148.1,153.9,159.6,165.8,173.1,183.1,191.5)},
            16: {"M":(154.2,164.5,176.9,185.9,193.6,200.8,207.9,215.6,224.6,237.0,247.2),
                 "F":(117.5,125.6,135.5,142.7,148.8,154.6,160.4,166.6,173.8,183.9,192.2)},
            17: {"M":(158.3,168.9,181.6,190.7,198.5,205.8,213.1,221.0,230.1,242.7,253.2),
                 "F":(119.0,127.2,137.2,144.4,150.6,156.4,162.3,168.5,175.8,186.0,194.4)},
        },
        "tkd_context": {"Male": 242.97, "Female": 192.47, "tkd_source": "Kim & Nam (2021), adult TKD"},
        "note": "Data source corrected/verified against the actual Tomkinson et al. (2018) table text; the "
                "earlier figure in this dataset (attributed to a 2023 update) was derived from a web-fetch "
                "summary that could not be independently checked and is superseded by this directly-verified "
                "table. Note the column layout differs slightly from other age_full tables (11 centile points "
                "P5-P95, matching the original youth_percentiles_full format).",
    },

    "sit_ups_40": {
        "label": "Sit-ups (40 s)", "dimension": "Strength endurance",
        "unit": "reps", "direction": "higher", "basis": "AGE-GRADED youth general-population reference (EXACT protocol match)",
        "source": "PRIMARY: Deutscher Motorik-Test 6-18 (DMT), Bos et al. (2008), dvs (Deutsche Vereinigung fur "
                  "Sportwissenschaft), official German norm tables, ages 6-17/18, mean values by age/sex "
                  "(Tab. 9.11-9.34). Protocol changed to 40 s to match DMT exactly (was 60 s). "
                  "ADULT TKD CONTEXT: Kim & Nam (2021), 60 s, adult TKD (M 57.41 / F 54.20) -- different "
                  "duration, context only.",
        "lookup": "age_full_de",
        # Mean reps by age (M, F), DMT Sit-ups (SU), 40 s -- extracted and verified against source PDF:
        "by_age_mean": {6:(16.52,14.25),7:(18.42,16.02),8:(20.32,17.8),9:(22.22,19.58),10:(24.12,21.35),
                        11:(26.02,23.13),12:(27.43,23.13),13:(28.51,24.41),14:(29.59,24.9),
                        15:(30.68,25.39),16:(31.76,25.87),17:(32.85,26.36)},
        "tkd_context": {"Male": 57.41, "Female": 54.20, "tkd_source": "Kim & Nam (2021), adult TKD, 60 s protocol"},
        "note": "PROTOCOL CHANGE: sit-up duration changed from 60 s to 40 s to obtain an exact-match age/sex "
                "youth reference (DMT). Update methods chapter test protocol accordingly. No DOI (dvs committee "
                "report); available as full PDF (Bos et al., 2008).",
    },
    "push_ups_40": {
        "label": "Push-ups (40 s)", "dimension": "Strength endurance",
        "unit": "reps", "direction": "higher", "basis": "AGE-GRADED youth general-population reference (EXACT protocol match)",
        "source": "PRIMARY: Deutscher Motorik-Test 6-18 (DMT), Bos et al. (2008), dvs, official German norm "
                  "tables, ages 6-17/18, mean values by age/sex (Tab. 9.11-9.34), Liegestuetz (LS) item. "
                  "Protocol changed to 40 s to match DMT exactly (was 60 s / untimed). "
                  "ADULT reference (context): ACSM Health-Related Physical Fitness Assessment Manual, 1-min "
                  "protocol. TKD context: Formalioni (2020) senior / Markovic in Bridge (2014), 60 s.",
        "lookup": "age_full_de",
        # Mean reps by age (M, F), DMT Liegestuetz (LS), 40 s -- extracted and verified against source PDF.
        # NOTE: female values are frozen at 12.37 for ages 12-17 in the source itself (verified against
        # the original PDF pages, not an extraction error) -- see note below.
        "by_age_mean": {6:(8.21,8.81),7:(9.76,9.43),8:(10.3,10.04),9:(10.84,10.66),10:(11.39,11.27),
                        11:(11.93,11.89),12:(12.47,12.37),13:(13.02,12.37),14:(13.56,12.37),
                        15:(14.1,12.37),16:(14.65,12.37),17:(15.19,12.37)},
        "adult_reference": (36, 28),
        "tkd_context": {"Male": 44.30, "Female": 25.80,
                        "tkd_source": "M: Formalioni (2020) senior; F: Markovic in Bridge (2014) -- 60 s protocol"},
        "note": "PROTOCOL CHANGE: push-up duration changed from 60 s to 40 s to obtain an exact-match age/sex "
                "youth reference (DMT). Update methods chapter test protocol accordingly. Female DMT mean is "
                "identical (12.37) across ages 12-17 in the source data itself -- verified visually against the "
                "original PDF, not a parsing artifact; likely reflects DMT's normalisation approach around puberty. "
                "No DOI (dvs committee report); available as full PDF (Bos et al., 2008).",
    },
    "flamingo_balance": {
        "label": "Flamingo balance", "dimension": "Balance",
        "unit": "falls/60 s", "direction": "lower", "basis": "AGE-GRADED youth general-population reference (EXACT protocol match) -- CONFIRMED battery protocol",
        "source": "PRIMARY: Tomkinson et al. (2018), Br J Sports Med 52(22):1445-1456, doi: 10.1136/bjsports-2017-098253 "
                  "-- Eurofit meta-analysis, pooled n=123,655 European children/adolescents aged 9-17. Protocol: "
                  "stand on the dominant leg on a 3 cm-wide beam, free leg bent with foot against the standing "
                  "leg's thigh, hands on hips, count falls (foot touches ground or restart needed) in 60 s. "
                  "FEWER falls = better balance (direction reversed vs. a timed hold).",
        "lookup": "age_full_de_lower",
        "by_age_mean": {9:(12,11),10:(12,11),11:(12,11),12:(12,11),13:(12,11),
                        14:(11,11),15:(10,10),16:(10,9),17:(10,9)},
        "note": "CONFIRMED as the battery's balance test, replacing the stork test (eyes-closed, timed single-leg "
                "hold), for two reasons: (1) no adequate youth reference exists for stork after exhaustive search "
                "-- Kim & Nam (2021) is adult male only (n=65); Condon & Cremin (2014) has a matching eyes-closed "
                "protocol but its data are not extractable from available sources; MoMo (in DMT, Bos et al., 2008) "
                "piloted a one-legged-stance item and explicitly excluded it from its normed battery for low "
                "discriminatory power and a skewed raw-score distribution -- while flamingo has a large, "
                "peer-reviewed, age/sex-specific youth reference. (2) Eyes-open balance (flamingo) is arguably "
                "more ecologically valid for taekwondo than eyes-closed (stork): kicks are performed with vision "
                "available in competition, so isolating proprioceptive balance under visual deprivation is not "
                "the sport-specific condition. Equipment cost: requires a narrow beam (~3 cm x 50 cm), a minor "
                "step up from bare floor. Update methods chapter test protocol description accordingly (equipment, "
                "eyes condition, scoring direction) -- see discussion_todos_40s_protocols.md section 1c.",
        "stork_legacy_context": {"Male": 35.70, "Female": None,
                                 "source": "Kim & Nam (2021), eyes-closed single-leg stance, adult male TKD (n=65) -- retained as adult TKD context only"},
    },

    # ---- criterion threshold (no distribution) ----
    "tapping": {
        "label": "Tapping (frequency)", "dimension": "Speed",
        "unit": "Hz", "direction": "higher", "basis": "criterion threshold",
        "source": "Hottenrott & Hoos (2013): >12 Hz = very good frequency speed (foot or hand). "
                  "Context: Makhlouf et al. (2022) ~8.35 taps/s elite (4 s).",
        "lookup": "criterion", "threshold_hz": 12.0,
        "note": "Eurofit 'plate tapping' (Tomkinson et al., 2018, Table 2, s to complete 25 cycles, ages 9-17, "
                "real percentile data) was evaluated as a general-population youth reference and NOT used as "
                "primary: Eurofit plate tapping is a HAND test (moving between two discs), while this battery's "
                "protocol is FOOT tapping -- a construct mismatch (different limb, different apparatus), the "
                "same category of problem ruled out for push-ups/balance. Hottenrott & Hoos' >12 Hz criterion "
                "explicitly covers foot-performed tapping and remains the primary reference.",
    },

    # ---- confirmed gap: no norm exists at any population level ----
    "squats_60": {
        "label": "Squats (60 s)", "dimension": "Strength endurance",
        "unit": "reps", "direction": "higher", "basis": "PLACEHOLDER — confirmed gap, no norm exists",
        "source": "No repetition-based bodyweight squat norm exists at ANY population level, in any peer-reviewed "
                  "source. Confirmed via: (1) Eurofit/DMT do not test squats; (2) ACSM Guidelines for Exercise "
                  "Testing and Prescription (11th ed., 2021) publish push-up norms but explicitly no bodyweight "
                  "squat norms (cited in Marathon Handbook, 2026); (3) McIntosh et al. (1998) — adult clinical/"
                  "back-pain population, isometric protocols, wrong construct; (4) van den Hoek et al. (2024, "
                  "n=809,986 powerlifters, incl. 12-17 youth bracket) — 1RM load-to-bodyweight ratio, not reps, "
                  "wrong construct; (5) chair-stand norms exist but only for older adults (60+), wrong purpose/age; "
                  "(6) wall-sit 'norms' checked as an alternative — same problem, no peer-reviewed source found. "
                  "PLACEHOLDER VALUES: Top End Sports home-squat test (topendsports.com), age 20-29 band, "
                  "informal aggregated/self-reported benchmark — NOT a peer-reviewed study, NOT age-specific "
                  "beyond one adult band, and explicitly weaker evidence than every other source in this file.",
        "lookup": "placeholder_sex",
        # Top End Sports, age 20-29 band only (Excellent floor used as the reference anchor, same
        # convention as push-ups' 'Superior' floor, for scoring consistency):
        "placeholder_reference": {"excellent": (35, 30), "average_band": ("27-29", "21-23")},
        "note": "Documented, citable gap — not an under-searched one (peer-reviewed AND general fitness-testing "
                "literature both checked, including a wall-sit alternative). Scored against a non-peer-reviewed "
                "placeholder (Top End Sports, adult 20-29 only) so the tool still gives feedback; the UI/thesis "
                "must flag this distinctly from every other (peer-reviewed) reference in the battery, and the "
                "gap itself should be stated as a limitation and minor finding in the discussion.",
    },

    # ---- context only, not scored ----
    "anthropometry": {
        "label": "Anthropometry (BMI)", "dimension": "Anthropometry",
        "unit": "kg/m²", "direction": None, "basis": "context (not scored)",
        "source": "Pion et al. (2019), elite taekwondo reference 12-17.",
        "lookup": "context",
        # (BMI M, BMI F) by age — body fat % removed (not tested in this battery)
        "by_age": {12:(17.03,16.83),13:(17.42,17.70),14:(18.55,18.96),
                   15:(19.50,19.95),16:(20.23,19.97),17:(21.08,20.52)},
    },
}


def _sex_i(sex): return 0 if str(sex).lower().startswith("m") else 1

def get_reference(test, sex, age):
    """Return (reference_value, note) for a scored test, or (None, reason)."""
    n = NORMS[test]; i = _sex_i(sex); lk = n["lookup"]
    if lk == "age":
        a = max(12, min(17, age))
        note = "" if 12 <= age <= 17 else f"age clamped to {a} (reference covers 12-17)"
        return n["by_age"][a][i], note
    if lk == "category":
        for (lo, hi), v in n["by_category"].items():
            if lo <= age <= hi:
                return v[i], "category reference"
        return None, "no category matched"
    if lk == "sex":
        v = n["by_sex"][i]
        if v is None: return None, "no value for this sex"
        note = "adult reference — not age-adjusted"
        return v, note
    if lk == "sex_or_age":
        # push-ups: youth (10-17) -> Santos et al. (2014) pending; adult (18+) -> ACSM 'Superior' band floor
        if age < 18:
            return None, "youth reference pending — fill Santos et al. (2014) percentiles by age"
        v = n["adult_reference"][i]
        return v, "adult general-population reference (ACSM, 'Superior' band floor, 1-min protocol)"
    if lk == "age_full":
        a = max(min(n["youth_percentiles_full"].keys()), min(age, max(n["youth_percentiles_full"].keys())))
        note = "" if a == age else f"age clamped to {a} (reference range limited)"
        p50 = n["youth_percentiles_full"][a]["M" if i == 0 else "F"][5]  # 11-value tuple: P5,P10,P20,P30,P40,P50,P60,P70,P80,P90,P95 -> index 5 = P50
        return p50, (note or "youth P50 reference")
    if lk == "age_bands_85th":
        a = max(min(n["by_age_85th"]), min(age, max(n["by_age_85th"])))
        note = "85th-percentile (Presidential Award) benchmark" + ("" if a == age else f"; age clamped to {a}")
        return n["by_age_85th"][a][i], note
    if lk == "age_bands_single":
        a = max(min(n["by_age_single"]), min(age, max(n["by_age_single"])))
        note = "Presidential single-benchmark (2026 official standard)" + ("" if a == age else f"; age clamped to {a}")
        return n["by_age_single"][a][i], note
    if lk == "age_full_de":
        a = max(min(n["by_age_mean"]), min(age, max(n["by_age_mean"])))
        note = "youth mean reference (exact protocol match)" + ("" if a == age else f"; age clamped to {a}")
        return n["by_age_mean"][a][i], note
    if lk == "age_full_de_lower":
        a = max(min(n["by_age_mean"]), min(age, max(n["by_age_mean"])))
        note = "youth mean reference, lower=better (exact protocol match)" + ("" if a == age else f"; age clamped to {a}")
        return n["by_age_mean"][a][i], note
    if lk == "criterion":
        return n["threshold_hz"], "criterion (>12 Hz); not a percentile"
    if lk == "placeholder_sex":
        v = n["placeholder_reference"]["excellent"][i]
        return v, "⚠ NON-PEER-REVIEWED placeholder (Top End Sports, adult 20-29 only) — confirmed gap, see source"
    return None, n["basis"]

def score(raw, reference, direction):
    """% of reference (direction-aware). Higher = closer to / above reference."""
    if not reference:
        return None
    pct = (raw / reference) if direction == "higher" else (reference / raw)
    return max(0.0, pct * 100.0)

def band(pct):
    if pct is None:  return "not scored"
    if pct < 60:     return "developing"
    if pct < 80:     return "below reference"
    if pct < 95:     return "approaching reference"
    if pct < 105:    return "at reference"
    return "above reference"


if __name__ == "__main__":
    # quick demo
    for t in ("vertical_jump", "yoyo_vo2max", "broad_jump", "flamingo_balance"):
        ref, note = get_reference(t, "Male", 14)
        print(f"{t:14s} ref={ref} ({note})  source: {NORMS[t]['source'][:45]}…")
