import re
import statistics
from datetime import date

import plotly.graph_objects as go
import streamlit as st

import norms_data
import yoyo_table

st.set_page_config(page_title="Taekwondo Talent Profile", layout="wide")

ATHLETE_LEVEL_CONTEXT_TESTS = {"sit_reach", "broad_jump", "push_ups_40"}
LOWER_DIRECTION_CAP = 200.0
NOT_TESTED = "-- not tested --"

DIMENSION_ORDER = [
    "Anthropometry", "Speed", "Explosive strength", "Flexibility",
    "Strength endurance", "Balance", "Endurance",
]

DIMENSION_DE = {
    "Anthropometry": "Anthropometrie",
    "Speed": "Schnelligkeit",
    "Explosive strength": "Explosivkraft",
    "Flexibility": "Beweglichkeit",
    "Strength endurance": "Kraftausdauer",
    "Balance": "Gleichgewicht",
    "Endurance": "Ausdauer",
}

BAND_COLORS = {
    "developing": "#c0392b",
    "below reference": "#d9822b",
    "approaching reference": "#c9a227",
    "at reference": "#2e8b57",
    "above reference": "#2166ac",
    "not scored": "#888888",
}

BAND_DE = {
    "developing": "im Aufbau",
    "below reference": "unter Referenz",
    "approaching reference": "nähert sich der Referenz",
    "at reference": "auf Referenzniveau",
    "above reference": "über Referenz",
    "not scored": "nicht bewertet",
}

TEST_LABEL_DE = {
    "anthropometry": "Anthropometrie (BMI)",
    "tapping": "Tapping (Frequenz)",
    "broad_jump": "Standweitsprung",
    "vertical_jump": "Vertikalsprung (Wandmethode ≈ CMJ)",
    "sit_reach": "Rumpfbeugen (Sit-and-Reach)",
    "sit_ups_40": "Sit-ups (40 s)",
    "push_ups_40": "Liegestütze (40 s)",
    "squats_60": "Kniebeugen (60 s)",
    "flamingo_balance": "Flamingo-Balance",
    "yoyo_vo2max": "Yo-Yo IR1 → VO₂max",
}

TEST_DESCRIPTIONS = {
    "en": {
        "anthropometry": (
            "Body mass: calibrated digital scale, participant in underwear. Height: stadiometer, "
            "standing upright, heels against the back of the plate. Sitting height: same stadiometer, "
            "seated with a straight back against the backboard; leg length = standing height − sitting "
            "height. Arm span: tape measure, fingertip to fingertip, arms extended horizontally at "
            "shoulder height. This tool scores BMI (weight / height²) only — sitting height, leg length "
            "and arm span are part of the full protocol but not entered or scored here. "
            "Source: this battery's methods chapter, Appendix X.1."
        ),
        "tapping": (
            "Performed on an even, firm surface with two marked adjacent squares. Standing with one foot "
            "on each square, alternate foot contacts between the squares as rapidly as possible for 15 "
            "seconds, counted by an examiner. Two attempts with adequate rest between them; best result "
            "recorded. Athlete must be fatigue-free before testing. Scored against a >12 Hz criterion "
            "threshold, not a percentile. Source: this battery's methods chapter, Appendix X.2; "
            "threshold: Hottenrott & Hoos (2013)."
        ),
        "broad_jump": (
            "Standing behind a marked line, feet shoulder-width apart. After a preparatory arm "
            "countermovement and knee bend, jump forward as far as possible and land on both feet. "
            "Distance is measured from the front edge of the start line to the nearest heel on landing. "
            "Three attempts; best result recorded (cm). "
            "Source: this battery's methods chapter, Appendix X.3."
        ),
        "vertical_jump": (
            "Wall method: standing flat-footed next to a calibrated wall, mark standing reach height "
            "with the dominant arm. Then perform a maximal countermovement jump with arm swing and mark "
            "the highest point reached; jump height = jump-reach − standing-reach. Where a contact mat "
            "is available, jump height is calculated from flight time instead. Three attempts; best "
            "result recorded (cm). Source: this battery's methods chapter, Appendix X.4."
        ),
        "sit_reach": (
            "Seated, legs fully extended, feet flat against a standardised measuring box. Box "
            "zero-point: 15 cm at the toes. Arms extended, hands overlapping, reach forward slowly "
            "without bending the knees and hold for 2 seconds. Three attempts; best result recorded "
            "(cm). Source: this battery's methods chapter, Appendix X.8."
        ),
        "sit_ups_40": (
            "Supine, knees bent ~90°, feet flat and secured (partner or fixed bar), arms crossed over "
            "the chest or fingertips at the temples. A complete repetition: rise until the elbows touch "
            "the knees, then return until the upper back touches the floor. Maximum repetitions in 40 "
            "seconds recorded. Source: this battery's methods chapter, Appendix X.5."
        ),
        "push_ups_40": (
            "Prone, hands slightly wider than shoulder-width, arms fully extended, body in a straight "
            "line from head to heels. A complete repetition: lower the chest until the elbows reach "
            "~90°, then return to the start position. Maximum repetitions in 40 seconds recorded. "
            "Source: this battery's methods chapter, Appendix X.6."
        ),
        "squats_60": (
            "Standing, feet slightly wider than shoulder-width, toes angled 15–30° outward, arms "
            "extended forward or crossed over the chest. A complete repetition: descend until the "
            "thighs are parallel to the floor, then return to full standing extension. Maximum "
            "correctly completed repetitions in 60 seconds recorded. "
            "Source: this battery's methods chapter, Appendix X.7."
        ),
        "flamingo_balance": (
            "Stand on the dominant leg on a narrow beam, hands on the hips, free leg flexed with its "
            "foot held against the standing leg's thigh. If no standardised beam is available, a "
            "stable, narrow raised surface of comparable width (e.g. a punching pad or yoga block) may "
            "be substituted. Count the number of falls (free foot touches the ground, or a restart is "
            "needed) within 60 seconds — fewer falls is better. "
            "Source: this battery's methods chapter, Appendix X.9."
        ),
        "yoyo_vo2max": (
            "Repeated 20 m shuttle runs between a starting, turning and finishing line at progressively "
            "increasing speed, controlled by audio signal. Between shuttles: a 10-second active recovery "
            "(5 m out-and-back jogging). The test ends when the athlete fails to reach the line in time "
            "on two consecutive occasions. Record the final completed level.shuttle reached, as on the "
            "recording sheet. Source: this battery's methods chapter, Appendix X.10; "
            "VO2max conversion: Formalioni et al. (2020)."
        ),
    },
    "de": {
        "anthropometry": (
            "Körpermasse: kalibrierte Digitalwaage, Teilnehmer in Unterwäsche. Körpergröße: Stadiometer, "
            "aufrecht stehend, Fersen an der Rückwand. Sitzhöhe: gleiches Stadiometer, sitzend mit "
            "geradem Rücken an der Rückenlehne; Beinlänge = Körpergröße − Sitzhöhe. Armspannweite: "
            "Maßband, Fingerspitze zu Fingerspitze, Arme horizontal auf Schulterhöhe ausgestreckt. "
            "Dieses Tool berechnet nur den BMI (Gewicht / Größe²) — Sitzhöhe, Beinlänge und "
            "Armspannweite gehören zum vollständigen Protokoll, werden hier aber nicht erfasst oder "
            "bewertet. Quelle: Methodenkapitel dieser Testbatterie, Anhang X.1."
        ),
        "tapping": (
            "Durchführung auf ebenem, festem Untergrund mit zwei markierten, benachbarten Feldern. Im "
            "Stand mit je einem Fuß auf einem Feld werden die Fußkontakte 15 Sekunden lang so schnell "
            "wie möglich zwischen den Feldern gewechselt, gezählt von einer Testperson. Zwei Versuche "
            "mit ausreichender Pause dazwischen; das beste Ergebnis wird gewertet. Der Athlet muss vor "
            "dem Test ausgeruht sein. Bewertung anhand eines Schwellenwerts von >12 Hz, kein Perzentil. "
            "Quelle: Methodenkapitel dieser Testbatterie, Anhang X.2; Schwellenwert: Hottenrott & Hoos "
            "(2013)."
        ),
        "broad_jump": (
            "Stand hinter einer markierten Linie, Füße schulterbreit. Nach einer vorbereitenden "
            "Armschwung- und Kniebeugebewegung so weit wie möglich nach vorne springen und beidbeinig "
            "landen. Die Weite wird von der vorderen Kante der Startlinie bis zur nächstgelegenen "
            "Ferse bei der Landung gemessen. Drei Versuche; das beste Ergebnis wird in Zentimetern "
            "gewertet. Quelle: Methodenkapitel dieser Testbatterie, Anhang X.3."
        ),
        "vertical_jump": (
            "Wandmethode: im Stand mit flachen Füßen neben einer kalibrierten Wand wird die "
            "Standreichhöhe mit dem dominanten Arm markiert. Anschließend erfolgt ein maximaler "
            "Gegenbewegungssprung mit Armschwung, bei dem der höchste erreichte Punkt markiert wird; "
            "Sprunghöhe = Sprung-Reichhöhe − Standreichhöhe. Falls eine Kontaktmatte verfügbar ist, "
            "wird die Sprunghöhe stattdessen aus der Flugzeit berechnet. Drei Versuche; das beste "
            "Ergebnis wird in Zentimetern gewertet. Quelle: Methodenkapitel dieser Testbatterie, "
            "Anhang X.4."
        ),
        "sit_reach": (
            "Sitzend, Beine vollständig gestreckt, Füße flach an einer standardisierten Messbox. "
            "Nullpunkt der Box: 15 cm bei den Zehenspitzen. Arme ausgestreckt, Hände "
            "übereinandergelegt, langsam so weit wie möglich nach vorne reichen, ohne die Knie zu "
            "beugen, und 2 Sekunden halten. Drei Versuche; das beste Ergebnis wird in Zentimetern "
            "gewertet. Quelle: Methodenkapitel dieser Testbatterie, Anhang X.8."
        ),
        "sit_ups_40": (
            "Rückenlage, Knie ca. 90° gebeugt, Füße flach aufgesetzt und fixiert (durch Partner oder "
            "feste Stange), Arme vor der Brust verschränkt oder Fingerspitzen an den Schläfen. Eine "
            "vollständige Wiederholung: Oberkörper aufrichten, bis die Ellbogen die Knie berühren, "
            "dann zurück, bis der obere Rücken den Boden berührt. Maximale Wiederholungszahl in 40 "
            "Sekunden wird gewertet. Quelle: Methodenkapitel dieser Testbatterie, Anhang X.5."
        ),
        "push_ups_40": (
            "Bauchlage, Hände etwas breiter als schulterbreit, Arme vollständig gestreckt, Körper in "
            "gerader Linie von Kopf bis Ferse. Eine vollständige Wiederholung: die Brust absenken, bis "
            "die Ellbogen ca. 90° erreichen, dann zurück in die Ausgangsposition. Maximale "
            "Wiederholungszahl in 40 Sekunden wird gewertet. Quelle: Methodenkapitel dieser "
            "Testbatterie, Anhang X.6."
        ),
        "squats_60": (
            "Stand, Füße etwas breiter als schulterbreit, Zehen 15–30° nach außen gedreht, Arme nach "
            "vorne gestreckt oder vor der Brust verschränkt. Eine vollständige Wiederholung: absenken, "
            "bis die Oberschenkel parallel zum Boden sind, dann zurück in die volle Streckung. "
            "Maximale Anzahl korrekt ausgeführter Wiederholungen in 60 Sekunden wird gewertet. "
            "Quelle: Methodenkapitel dieser Testbatterie, Anhang X.7."
        ),
        "flamingo_balance": (
            "Stand auf dem dominanten Bein auf einem schmalen Balken, Hände an den Hüften, das "
            "Spielbein angewinkelt mit dem Fuß am Oberschenkel des Standbeins. Ist kein "
            "standardisierter Balken verfügbar, kann eine stabile, schmale erhöhte Fläche "
            "vergleichbarer Breite (z. B. ein Schlagpolster oder ein Yoga-Block) verwendet werden. "
            "Gezählt wird die Anzahl der Stürze (Spielfuß berührt den Boden, oder ein Neustart ist "
            "nötig) innerhalb von 60 Sekunden — weniger Stürze bedeuten besseres Gleichgewicht. "
            "Quelle: Methodenkapitel dieser Testbatterie, Anhang X.9."
        ),
        "yoyo_vo2max": (
            "Wiederholte 20-m-Shuttle-Läufe zwischen Start-, Wende- und Ziellinie bei stufenweise "
            "steigender Geschwindigkeit, gesteuert durch akustisches Signal. Zwischen den Läufen: 10 "
            "Sekunden aktive Erholung (5 m hin und zurück joggen). Der Test endet, wenn der Athlet die "
            "Linie zweimal in Folge nicht rechtzeitig erreicht. Erfasst wird die zuletzt vollständig "
            "erreichte Stufe (Level.Shuttle), wie auf dem Protokollbogen. Quelle: Methodenkapitel "
            "dieser Testbatterie, Anhang X.10; VO2max-Umrechnung: Formalioni et al. (2020)."
        ),
    },
}

UI = {
    "en": {
        "title": "Taekwondo Talent Profile Tool",
        "subtitle": "Youth taekwondo talent identification — field-test battery scored against normative references.",
        "athlete_info_header": "Athlete information",
        "age": "Age (years)", "sex": "Sex", "weight": "Weight (kg)", "height": "Height (cm)",
        "experience": "Experience level",
        "sex_male": "Male", "sex_female": "Female",
        "exp_beginner": "Beginner", "exp_intermediate": "Intermediate", "exp_advanced": "Advanced",
        "field_tests_header": "Field tests",
        "skip_caption": "Leave any test blank to skip it.",
        "anthro_subheader": "Anthropometry",
        "anthro_caption": "Computed automatically from weight/height above (BMI, kg/m²).",
        "how_to_perform": "ℹ️ How to perform",
        "speed_subheader": "Speed", "tapping_label": "Tapping frequency (Hz)",
        "explosive_subheader": "Explosive strength",
        "broad_jump_label": "Standing broad jump (cm)", "vertical_jump_label": "Vertical jump (cm)",
        "flexibility_subheader": "Flexibility", "sit_reach_label": "Sit-and-reach (cm)",
        "strength_endurance_subheader": "Strength endurance",
        "sit_ups_label": "Sit-ups, 40 s (reps)", "push_ups_label": "Push-ups, 40 s (reps)",
        "squats_label": "Squats, 60 s (reps)",
        "balance_subheader": "Balance", "flamingo_label": "Flamingo balance (falls / 60 s)",
        "endurance_subheader": "Endurance",
        "yoyo_label": "Yo-Yo IR1 — level reached (Level.Shuttle, as on the recording sheet)",
        "not_tested": "-- not tested --",
        "compute_button": "Compute profile",
        "results_header": "Results",
        "no_tests_info": "No tests entered yet — fill in at least one field test above and press Compute.",
        "performance_profile_header": "Performance profile",
        "profile_caption": ("Points are colored by performance band (same scale as the test cards above), "
                             "not just position on the chart."),
        "profile_trace_name": "Profile", "reference_trace_name": "Reference (100%)",
        "download_button": "Download report (.txt)",
        "raw": "Raw", "reference": "Reference", "pct_of_reference": "% of reference",
        "pct_of_threshold": "% of threshold (closeness)", "band_col": "Band", "score_col": "Score", "na": "n/a",
        "source_prefix": "Source:", "context_prefix": "For context (not used for scoring):",
        "capped_caption": ("Capped at {cap:.0f}% — beyond this the raw ratio is no longer a meaningful "
                            "measurement (fewer-is-better tests are unbounded as the raw value nears zero)."),
        "badge_placeholder": "⚠ PLACEHOLDER — non-peer-reviewed",
        "badge_criterion": "CRITERION — not a percentile",
        "badge_context": "context only — not scored",
        "report_title": "TAEKWONDO TALENT PROFILE REPORT",
        "report_generated": "Generated:", "report_athlete": "ATHLETE",
        "report_age": "Age:", "report_sex": "Sex:", "report_experience": "Experience:",
        "report_weight": "Weight:", "report_height": "Height:",
        "report_test_results": "TEST RESULTS", "report_raw": "Raw:", "report_reference": "Reference:",
        "report_source": "Source:", "report_score": "Score:", "report_note": "Note:",
        "report_context": "Context (not scored):",
        "report_dim_summary": "DIMENSION SUMMARY (excludes anthropometry)",
    },
    "de": {
        "title": "Taekwondo Talentprofil-Tool",
        "subtitle": "Talentidentifikation im Jugend-Taekwondo — Testbatterie bewertet anhand von Normwerten.",
        "athlete_info_header": "Sportlerdaten",
        "age": "Alter (Jahre)", "sex": "Geschlecht", "weight": "Gewicht (kg)", "height": "Größe (cm)",
        "experience": "Erfahrungsstufe",
        "sex_male": "Männlich", "sex_female": "Weiblich",
        "exp_beginner": "Anfänger", "exp_intermediate": "Fortgeschritten", "exp_advanced": "Erfahren",
        "field_tests_header": "Testbatterie",
        "skip_caption": "Jeden Test leer lassen, um ihn zu überspringen.",
        "anthro_subheader": "Anthropometrie",
        "anthro_caption": "Wird automatisch aus Gewicht/Größe oben berechnet (BMI, kg/m²).",
        "how_to_perform": "ℹ️ Durchführung",
        "speed_subheader": "Schnelligkeit", "tapping_label": "Tapping-Frequenz (Hz)",
        "explosive_subheader": "Explosivkraft",
        "broad_jump_label": "Standweitsprung (cm)", "vertical_jump_label": "Vertikalsprung (cm)",
        "flexibility_subheader": "Beweglichkeit", "sit_reach_label": "Rumpfbeugen (cm)",
        "strength_endurance_subheader": "Kraftausdauer",
        "sit_ups_label": "Sit-ups, 40 s (Wdh.)", "push_ups_label": "Liegestütze, 40 s (Wdh.)",
        "squats_label": "Kniebeugen, 60 s (Wdh.)",
        "balance_subheader": "Gleichgewicht", "flamingo_label": "Flamingo-Balance (Stürze / 60 s)",
        "endurance_subheader": "Ausdauer",
        "yoyo_label": "Yo-Yo IR1 — erreichte Stufe (Level.Shuttle, wie auf dem Protokollbogen)",
        "not_tested": "-- nicht getestet --",
        "compute_button": "Profil berechnen",
        "results_header": "Ergebnisse",
        "no_tests_info": "Noch keine Tests eingetragen — mindestens einen Test oben ausfüllen und Berechnen drücken.",
        "performance_profile_header": "Leistungsprofil",
        "profile_caption": ("Punkte sind nach Leistungskategorie eingefärbt (gleiche Skala wie bei den "
                             "Testkarten oben), nicht nur nach Position im Diagramm."),
        "profile_trace_name": "Profil", "reference_trace_name": "Referenz (100%)",
        "download_button": "Bericht herunterladen (.txt)",
        "raw": "Rohwert", "reference": "Referenz", "pct_of_reference": "% der Referenz",
        "pct_of_threshold": "% der Schwelle (Annäherung)", "band_col": "Kategorie", "score_col": "Ergebnis",
        "na": "k. A.",
        "source_prefix": "Quelle:", "context_prefix": "Zum Vergleich (nicht in die Bewertung einbezogen):",
        "capped_caption": ("Begrenzt auf {cap:.0f}% — darüber hinaus ist das rohe Verhältnis keine "
                            "sinnvolle Messgröße mehr (bei Tests mit 'weniger ist besser' ist der Wert "
                            "unbegrenzt, je näher der Rohwert an null liegt)."),
        "badge_placeholder": "⚠ PLATZHALTER — nicht peer-reviewed",
        "badge_criterion": "KRITERIUM — kein Perzentil",
        "badge_context": "nur Kontext — nicht bewertet",
        "report_title": "TAEKWONDO TALENTPROFIL-BERICHT",
        "report_generated": "Erstellt am:", "report_athlete": "SPORTLER",
        "report_age": "Alter:", "report_sex": "Geschlecht:", "report_experience": "Erfahrung:",
        "report_weight": "Gewicht:", "report_height": "Größe:",
        "report_test_results": "TESTERGEBNISSE", "report_raw": "Rohwert:", "report_reference": "Referenz:",
        "report_source": "Quelle:", "report_score": "Ergebnis:", "report_note": "Hinweis:",
        "report_context": "Kontext (nicht bewertet):",
        "report_dim_summary": "DIMENSIONS-ÜBERSICHT (ohne Anthropometrie)",
    },
}


def translate_note(note, lang):
    if lang != "de" or not note:
        return note
    exact = {
        "category reference": "Kategorie-Referenz",
        "no category matched": "keine passende Kategorie gefunden",
        "youth P50 reference": "Jugend-P50-Referenz",
        "criterion (>12 Hz); not a percentile": "Kriterium (>12 Hz); kein Perzentil",
    }
    if note in exact:
        return exact[note]
    if note.startswith("⚠ NON-PEER-REVIEWED placeholder"):
        return ("⚠ NICHT PEER-REVIEWED Platzhalter (Top End Sports, nur Erwachsene 20–29) — "
                "bestätigte Datenlücke, siehe Quelle")
    m = re.match(r"age clamped to (\S+) \(reference covers (\S+)-(\S+)\)", note)
    if m:
        return f"Alter auf {m.group(1)} begrenzt (Referenz deckt {m.group(2)}-{m.group(3)} ab)"
    m = re.match(r"age clamped to (\S+) \(reference range limited\)", note)
    if m:
        return f"Alter auf {m.group(1)} begrenzt (Referenzbereich eingeschränkt)"
    for prefix, prefix_de in (
        ("youth mean reference, lower=better (exact protocol match)",
         "Jugend-Mittelwert-Referenz, niedriger=besser (exakte Protokollübereinstimmung)"),
        ("youth mean reference (exact protocol match)",
         "Jugend-Mittelwert-Referenz (exakte Protokollübereinstimmung)"),
    ):
        if note.startswith(prefix):
            rest = note[len(prefix):].replace("; age clamped to ", "; Alter begrenzt auf ")
            return prefix_de + rest
    return note


def test_info_popover(container, test_key, lang):
    with container.popover(UI[lang]["how_to_perform"]):
        st.write(TEST_DESCRIPTIONS[lang][test_key])


def sex_index(sex):
    return 0 if sex == "Male" else 1


def get_anthropometry_reference(sex, age, lang):
    n = norms_data.NORMS["anthropometry"]
    ages = n["by_age"]
    a = max(min(ages), min(age, max(ages)))
    if a == age:
        note = ""
    elif lang == "de":
        note = f"Alter auf {a} begrenzt (Referenz deckt {min(ages)}-{max(ages)} ab)"
    else:
        note = f"age clamped to {a} (reference covers {min(ages)}-{max(ages)})"
    return ages[a][sex_index(sex)], note


def get_secondary_context(test_key, sex, age, lang):
    n = norms_data.NORMS[test_key]
    if test_key == "sit_reach":
        overlay = n["tkd_elite_overlay"]
        a = max(min(overlay), min(age, max(overlay)))
        v = overlay[a][sex_index(sex)]
        if lang == "de":
            return f"Athletenniveau (Ziel Elite-TKD, andere Referenzpopulation): {v:.1f} {n['unit']}"
        return f"athlete-level (elite TKD target, different reference population): {v:.1f} {n['unit']}"
    if test_key in ("broad_jump", "push_ups_40"):
        tkd = n["tkd_context"]
        v = tkd["Male" if sex == "Male" else "Female"]
        if lang == "de":
            flag = " — andere Testdauer (60 s statt der 40 s dieser Batterie)" if test_key == "push_ups_40" else ""
            return f"Athletenniveau (Erwachsenen-TKD, nicht zur Bewertung verwendet{flag}): {v:.1f} {n['unit']}"
        flag = " — different test duration (60s vs. this battery's 40s)" if test_key == "push_ups_40" else ""
        return f"athlete-level (adult TKD, not used for scoring{flag}): {v:.1f} {n['unit']}"
    if test_key == "flamingo_balance":
        ctx = n["stork_legacy_context"]
        v = ctx.get("Male" if sex == "Male" else "Female")
        if v is None:
            return None
        if lang == "de":
            return (f"nur historischer Kontext, NICHT vergleichbar (anderer Test/anderes Protokoll — "
                    f"Storchtest, Augen geschlossen): {v:.1f} — {ctx['source']}")
        return (f"legacy context only, NOT comparable (different test/protocol — stork, eyes-closed hold): "
                f"{v:.1f} — {ctx['source']}")
    if test_key == "yoyo_vo2max":
        gen = n["general_reference_context"]
        bracket = "<13" if age < 13 else ">=13"
        v = gen[bracket][sex_index(sex)]
        if lang == "de":
            return f"allgemeine Gesundheitsrisiko-Untergrenze für Jugendliche (KEIN Leistungsperzentil): {v:.1f} ml/kg/min"
        return f"general youth health-risk floor (NOT a performance percentile): {v:.1f} ml/kg/min"
    if test_key == "squats_60":
        band_str = n["placeholder_reference"]["average_band"][sex_index(sex)]
        if lang == "de":
            return f"informelle 'Durchschnitts'-Bandbreite (gleiche nicht peer-reviewte Quelle): {band_str} Wdh."
        return f"informal 'average' band (same non-peer-reviewed source): {band_str} reps"
    return None


def score_test(test_key, raw, sex, age, lang):
    n = norms_data.NORMS[test_key]
    if raw is None:
        return None

    if test_key == "anthropometry":
        ref, note = get_anthropometry_reference(sex, age, lang)
        return {
            "key": test_key, "label": n["label"], "dimension": n["dimension"], "unit": n["unit"],
            "raw": raw, "reference": ref, "pct": None, "pct_capped": False, "band": "not scored",
            "note": note, "source": n["source"], "context": None, "kind": "context",
        }

    ref, note = norms_data.get_reference(test_key, sex, age)
    note = translate_note(note, lang)
    pct_capped = False
    if ref is None:
        pct = None
    elif n["direction"] == "lower" and raw == 0:
        pct, pct_capped = LOWER_DIRECTION_CAP, True
    else:
        pct = norms_data.score(raw, ref, n["direction"])
        if n["direction"] == "lower" and pct > LOWER_DIRECTION_CAP:
            pct, pct_capped = LOWER_DIRECTION_CAP, True
    band = norms_data.band(pct)
    context = get_secondary_context(test_key, sex, age, lang) if test_key in (
        ATHLETE_LEVEL_CONTEXT_TESTS | {"flamingo_balance", "yoyo_vo2max", "squats_60"}) else None

    kind = "normal"
    if test_key == "squats_60":
        kind = "placeholder"
    elif test_key == "tapping":
        kind = "criterion"

    return {
        "key": test_key, "label": n["label"], "dimension": n["dimension"], "unit": n["unit"],
        "raw": raw, "reference": ref, "pct": pct, "pct_capped": pct_capped, "band": band, "note": note,
        "source": n["source"], "context": context, "kind": kind,
    }


def render_badge(text, color):
    st.markdown(
        f"<span style='background:{color};color:white;padding:2px 8px;"
        f"border-radius:10px;font-size:0.75em;font-weight:600;'>{text}</span>",
        unsafe_allow_html=True,
    )


def render_result(r, lang):
    t = UI[lang]
    label_display = TEST_LABEL_DE[r["key"]] if lang == "de" else r["label"]
    dim_display = DIMENSION_DE.get(r["dimension"], r["dimension"]) if lang == "de" else r["dimension"]
    band_display = BAND_DE.get(r["band"], r["band"]) if lang == "de" else r["band"]

    with st.container(border=True):
        top = st.columns([3, 1])
        with top[0]:
            st.markdown(f"**{label_display}**  \n*{dim_display}*")
        with top[1]:
            if r["kind"] == "placeholder":
                render_badge(t["badge_placeholder"], "#b03a2e")
            elif r["kind"] == "criterion":
                render_badge(t["badge_criterion"], "#5b6b8c")
            elif r["kind"] == "context":
                render_badge(t["badge_context"], "#888888")

        cols = st.columns([1, 1, 1, 1])
        with cols[0]:
            st.caption(t["raw"])
            st.markdown(f"### {r['raw']:.1f} {r['unit']}")
        with cols[1]:
            st.caption(t["reference"])
            st.markdown(f"### {r['reference']:.1f} {r['unit']}" if r["reference"] is not None else "### —")
        if r["pct"] is not None:
            pct_label = f"≥{r['pct']:.0f}%" if r["pct_capped"] else f"{r['pct']:.0f}%"
            with cols[2]:
                st.caption(t["pct_of_reference"] if r["kind"] != "criterion" else t["pct_of_threshold"])
                st.markdown(f"### {pct_label}")
            with cols[3]:
                st.caption(t["band_col"])
                render_badge(band_display, BAND_COLORS.get(r["band"], "#888888"))
            st.progress(min(r["pct"], 150) / 150)
            if r["pct_capped"]:
                st.caption(t["capped_caption"].format(cap=LOWER_DIRECTION_CAP))
        else:
            with cols[2]:
                st.caption(t["score_col"])
                st.markdown(f"### {t['na']}")

        st.caption(f"{t['source_prefix']} {r['source']}")
        if r["note"]:
            st.caption(f"⚠ {r['note']}")
        if r["context"]:
            st.caption(f"{t['context_prefix']} {r['context']}")


top_cols = st.columns([5, 1])
with top_cols[1]:
    lang_choice = st.selectbox("Language / Sprache", ["English", "Deutsch"], label_visibility="collapsed")
lang = "de" if lang_choice == "Deutsch" else "en"
t = UI[lang]

st.title(t["title"])
st.caption(t["subtitle"])

st.header(t["athlete_info_header"])
c1, c2, c3, c4, c5 = st.columns(5)
age = c1.number_input(t["age"], min_value=6, max_value=40, value=14, step=1)
sex = c2.selectbox(t["sex"], ["Male", "Female"],
                    format_func=lambda v: t["sex_male"] if v == "Male" else t["sex_female"])
weight = c3.number_input(t["weight"], min_value=0.0, value=None, step=0.5, placeholder=t["weight"])
height = c4.number_input(t["height"], min_value=0.0, value=None, step=0.5, placeholder=t["height"])
experience = c5.selectbox(
    t["experience"], ["Beginner", "Intermediate", "Advanced"],
    format_func=lambda v: {"Beginner": t["exp_beginner"], "Intermediate": t["exp_intermediate"],
                            "Advanced": t["exp_advanced"]}[v],
)

st.divider()

st.header(t["field_tests_header"])
st.caption(t["skip_caption"])

st.subheader(t["anthro_subheader"])
st.caption(t["anthro_caption"])
test_info_popover(st, "anthropometry", lang)

st.subheader(t["speed_subheader"])
tc = st.columns(3)
tapping = tc[0].number_input(t["tapping_label"], min_value=0.0, value=None, step=0.1, placeholder="Hz")
test_info_popover(tc[0], "tapping", lang)

st.subheader(t["explosive_subheader"])
ec = st.columns(3)
broad_jump = ec[0].number_input(t["broad_jump_label"], min_value=0.0, value=None, step=1.0, placeholder="cm")
test_info_popover(ec[0], "broad_jump", lang)
vertical_jump = ec[1].number_input(t["vertical_jump_label"], min_value=0.0, value=None, step=1.0, placeholder="cm")
test_info_popover(ec[1], "vertical_jump", lang)

st.subheader(t["flexibility_subheader"])
fc = st.columns(3)
sit_reach = fc[0].number_input(t["sit_reach_label"], min_value=-20.0, value=None, step=0.5, placeholder="cm")
test_info_popover(fc[0], "sit_reach", lang)

st.subheader(t["strength_endurance_subheader"])
sc = st.columns(3)
sit_ups = sc[0].number_input(t["sit_ups_label"], min_value=0, value=None, step=1, placeholder="0")
test_info_popover(sc[0], "sit_ups_40", lang)
push_ups = sc[1].number_input(t["push_ups_label"], min_value=0, value=None, step=1, placeholder="0")
test_info_popover(sc[1], "push_ups_40", lang)
squats = sc[2].number_input(t["squats_label"], min_value=0, value=None, step=1, placeholder="0")
test_info_popover(sc[2], "squats_60", lang)

st.subheader(t["balance_subheader"])
bc = st.columns(3)
flamingo = bc[0].number_input(t["flamingo_label"], min_value=0, value=None, step=1, placeholder="0")
test_info_popover(bc[0], "flamingo_balance", lang)

st.subheader(t["endurance_subheader"])
yc = st.columns(3)
yoyo_level = yc[0].selectbox(
    t["yoyo_label"], [NOT_TESTED] + yoyo_table.LEVELS,
    format_func=lambda v: t["not_tested"] if v == NOT_TESTED else v,
)
test_info_popover(yc[0], "yoyo_vo2max", lang)

st.divider()
compute = st.button(t["compute_button"], type="primary")

if compute:
    st.session_state["computed"] = True
    st.session_state["inputs"] = dict(
        age=age, sex=sex, weight=weight, height=height, experience=experience,
        tapping=tapping, broad_jump=broad_jump, vertical_jump=vertical_jump, sit_reach=sit_reach,
        sit_ups=sit_ups, push_ups=push_ups, squats=squats, flamingo=flamingo, yoyo_level=yoyo_level,
    )

if st.session_state.get("computed"):
    v = st.session_state["inputs"]
    bmi = (v["weight"] / ((v["height"] / 100) ** 2)) if v["weight"] and v["height"] else None
    yoyo_vo2max = None
    if v["yoyo_level"] != NOT_TESTED:
        dist = yoyo_table.distance_for_level(v["yoyo_level"])
        yoyo_vo2max = yoyo_table.vo2max_from_distance(dist)

    raw_by_test = {
        "anthropometry": bmi,
        "tapping": v["tapping"],
        "broad_jump": v["broad_jump"],
        "vertical_jump": v["vertical_jump"],
        "sit_reach": v["sit_reach"],
        "sit_ups_40": v["sit_ups"],
        "push_ups_40": v["push_ups"],
        "squats_60": v["squats"],
        "flamingo_balance": v["flamingo"],
        "yoyo_vo2max": yoyo_vo2max,
    }

    results = []
    for key, raw in raw_by_test.items():
        r = score_test(key, raw, v["sex"], v["age"], lang)
        if r is not None:
            results.append(r)

    st.header(t["results_header"])
    if not results:
        st.info(t["no_tests_info"])
    else:
        for dim in DIMENSION_ORDER:
            dim_results = [r for r in results if r["dimension"] == dim]
            if not dim_results:
                continue
            st.subheader(DIMENSION_DE.get(dim, dim) if lang == "de" else dim)
            for r in dim_results:
                render_result(r, lang)

        dim_scores = {}
        for r in results:
            if r["dimension"] == "Anthropometry" or r["pct"] is None:
                continue
            dim_scores.setdefault(r["dimension"], []).append(r["pct"])

        if dim_scores:
            st.header(t["performance_profile_header"])
            st.caption(t["profile_caption"])
            dims = list(dim_scores.keys())
            dims_display = [DIMENSION_DE.get(d, d) for d in dims] if lang == "de" else dims
            vals = [statistics.mean(dim_scores[d]) for d in dims]
            point_colors = [BAND_COLORS.get(norms_data.band(v), "#888888") for v in vals]
            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=vals + [vals[0]], theta=dims_display + [dims_display[0]], fill="toself",
                name=t["profile_trace_name"],
                line=dict(color="#5b6b8c"),
                marker=dict(color=point_colors + [point_colors[0]], size=11, line=dict(color="white", width=1)),
            ))
            fig.add_trace(go.Scatterpolar(r=[100] * (len(dims_display) + 1), theta=dims_display + [dims_display[0]],
                                           line=dict(dash="dot", color="gray"), name=t["reference_trace_name"]))
            fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, max(150, max(vals) + 10)])),
                               showlegend=True, height=450)
            st.plotly_chart(fig, use_container_width=True)
            legend_items = "  ".join(
                f"<span style='background:{BAND_COLORS[b]};color:white;padding:1px 8px;border-radius:8px;"
                f"font-size:0.75em;margin-right:4px;'>{BAND_DE[b] if lang == 'de' else b}</span>"
                for b in BAND_COLORS if b != "not scored"
            )
            st.markdown(legend_items, unsafe_allow_html=True)

        lines = []
        lines.append(t["report_title"])
        lines.append(f"{t['report_generated']} {date.today().isoformat()}")
        lines.append("")
        lines.append(t["report_athlete"])
        sex_display = t["sex_male"] if v["sex"] == "Male" else t["sex_female"]
        exp_display = {"Beginner": t["exp_beginner"], "Intermediate": t["exp_intermediate"],
                       "Advanced": t["exp_advanced"]}[v["experience"]]
        lines.append(f"  {t['report_age']} {v['age']}   {t['report_sex']} {sex_display}   "
                     f"{t['report_experience']} {exp_display}")
        if v["weight"] and v["height"]:
            lines.append(f"  {t['report_weight']} {v['weight']} kg   {t['report_height']} {v['height']} cm")
        lines.append("")
        lines.append(t["report_test_results"])
        for r in results:
            label_display = TEST_LABEL_DE[r["key"]] if lang == "de" else r["label"]
            dim_display = DIMENSION_DE.get(r["dimension"], r["dimension"]) if lang == "de" else r["dimension"]
            band_display = BAND_DE.get(r["band"], r["band"]) if lang == "de" else r["band"]
            lines.append(f"- {label_display} ({dim_display})")
            lines.append(f"    {t['report_raw']} {r['raw']:.1f} {r['unit']}")
            if r["reference"] is not None:
                lines.append(f"    {t['report_reference']} {r['reference']:.1f} {r['unit']}  |  "
                             f"{t['report_source']} {r['source']}")
            if r["pct"] is not None:
                pct_label = f"≥{r['pct']:.0f}%" if r["pct_capped"] else f"{r['pct']:.0f}%"
                lines.append(f"    {t['report_score']} {pct_label} ({band_display})")
            if r["note"]:
                lines.append(f"    {t['report_note']} {r['note']}")
            if r["context"]:
                lines.append(f"    {t['report_context']} {r['context']}")
        if dim_scores:
            lines.append("")
            lines.append(t["report_dim_summary"])
            for d in dims:
                d_display = DIMENSION_DE.get(d, d) if lang == "de" else d
                lines.append(f"  {d_display}: {statistics.mean(dim_scores[d]):.0f}%")

        report_text = "\n".join(lines)
        st.download_button(t["download_button"], data=report_text,
                            file_name=f"talent_profile_{date.today().isoformat()}.txt", mime="text/plain")
