import statistics
from datetime import date

import plotly.graph_objects as go
import streamlit as st

import norms_data
import yoyo_table

st.set_page_config(page_title="Taekwondo Talent Profile", layout="wide")

ATHLETE_LEVEL_CONTEXT_TESTS = {"sit_reach", "broad_jump", "push_ups_40"}
LOWER_DIRECTION_CAP = 200.0

DIMENSION_ORDER = [
    "Anthropometry", "Speed", "Explosive strength", "Flexibility",
    "Strength endurance", "Balance", "Endurance",
]

BAND_COLORS = {
    "developing": "#c0392b",
    "below reference": "#d9822b",
    "approaching reference": "#c9a227",
    "at reference": "#2e8b57",
    "above reference": "#2166ac",
    "not scored": "#888888",
}

TEST_DESCRIPTIONS = {
    "anthropometry": (
        "Body Mass Index (BMI), computed automatically from the weight (kg) and height (cm) "
        "entered above: BMI = weight / height². Not a performed test."
    ),
    "tapping": (
        "Foot tapping frequency (Hz). This battery uses FOOT tapping specifically — not Eurofit's "
        "hand plate-tapping test, which uses a different limb and apparatus and is therefore not "
        "used as this test's reference. Scored against a >12 Hz criterion threshold, not a percentile. "
        "Source: Hottenrott & Hoos (2013)."
    ),
    "broad_jump": (
        "Standing broad jump: feet shoulder-width apart, arm swing, knee bend, then jump forward and "
        "land on two feet. Distance is measured from the start line to the nearest heel on landing. "
        "Source: Tomkinson et al. (2018), Eurofit — exact protocol match to this battery."
    ),
    "vertical_jump": (
        "Vertical jump, wall method (approximates a countermovement jump, CMJ). Exact administration "
        "(reach marking, jump technique) is not specified in the reference data — follow this "
        "battery's methods chapter. Source: Pion et al. (2019), elite taekwondo reference."
    ),
    "sit_reach": (
        "Seated sit-and-reach: sit with legs straight, feet flat against the box, and reach forward "
        "as far as possible along the scale. Box convention: a score of 15 cm corresponds to the "
        "fingertips reaching the toes — match this zero-point to your box's calibration. "
        "Source: Tomkinson et al. (2018), Eurofit."
    ),
    "sit_ups_40": (
        "Maximum sit-ups completed in 40 seconds (Deutscher Motorik-Test 'Sit-ups' item; duration "
        "changed from the DMT's original 60 s to 40 s to match this battery). Exact form (hand "
        "position, knee angle) is not specified in the reference data — follow this battery's "
        "methods chapter. Source: Bos et al. (2008)."
    ),
    "push_ups_40": (
        "Maximum push-ups completed in 40 seconds (Deutscher Motorik-Test 'Liegestütz' item; "
        "duration changed from 60 s / untimed to 40 s to match this battery). Exact form is not "
        "specified in the reference data — follow this battery's methods chapter. "
        "Source: Bos et al. (2008)."
    ),
    "squats_60": (
        "Maximum bodyweight squats completed in 60 seconds. No standardized, peer-reviewed protocol "
        "exists for this item (see the placeholder warning below) — exact form is not specified in "
        "the reference data; follow this battery's methods chapter."
    ),
    "flamingo_balance": (
        "Stand on the dominant leg on a narrow (~3 cm) beam, free leg bent so its foot rests against "
        "the standing leg's thigh, hands on hips. Count the number of falls (foot touches the ground, "
        "or a restart is needed) within 60 seconds — fewer falls is better. "
        "Source: Tomkinson et al. (2018), Eurofit."
    ),
    "yoyo_vo2max": (
        "Yo-Yo Intermittent Recovery Test Level 1: run 20 m out and 20 m back (40 m total) between "
        "two markers, paced by audio signals that periodically increase the required speed, with a "
        "10-second active recovery between each 40 m shuttle. The test ends when you can no longer "
        "keep pace. Record the level.shuttle reached, as on the official recording sheet. "
        "Source: theyoyotest.com; VO2max conversion: Formalioni et al. (2020)."
    ),
}


def test_info_popover(container, test_key):
    with container.popover("ℹ️ How to perform"):
        st.write(TEST_DESCRIPTIONS[test_key])


def sex_index(sex):
    return 0 if sex == "Male" else 1


def get_anthropometry_reference(sex, age):
    n = norms_data.NORMS["anthropometry"]
    ages = n["by_age"]
    a = max(min(ages), min(age, max(ages)))
    note = "" if a == age else f"age clamped to {a} (reference covers {min(ages)}-{max(ages)})"
    return ages[a][sex_index(sex)], note


def get_secondary_context(test_key, sex, age):
    n = norms_data.NORMS[test_key]
    if test_key == "sit_reach":
        overlay = n["tkd_elite_overlay"]
        a = max(min(overlay), min(age, max(overlay)))
        v = overlay[a][sex_index(sex)]
        return f"athlete-level (elite TKD target, different reference population): {v:.1f} {n['unit']}"
    if test_key in ("broad_jump", "push_ups_40"):
        tkd = n["tkd_context"]
        v = tkd["Male" if sex == "Male" else "Female"]
        protocol_flag = " — different test duration (60s vs. this battery's 40s)" if test_key == "push_ups_40" else ""
        return f"athlete-level (adult TKD, not used for scoring{protocol_flag}): {v:.1f} {n['unit']}"
    if test_key == "flamingo_balance":
        ctx = n["stork_legacy_context"]
        v = ctx.get("Male" if sex == "Male" else "Female")
        if v is None:
            return None
        return (f"legacy context only, NOT comparable (different test/protocol — stork, eyes-closed hold): "
                f"{v:.1f} — {ctx['source']}")
    if test_key == "yoyo_vo2max":
        gen = n["general_reference_context"]
        bracket = "<13" if age < 13 else ">=13"
        v = gen[bracket][sex_index(sex)]
        return f"general youth health-risk floor (NOT a performance percentile): {v:.1f} ml/kg/min"
    if test_key == "squats_60":
        band_str = n["placeholder_reference"]["average_band"][sex_index(sex)]
        return f"informal 'average' band (same non-peer-reviewed source): {band_str} reps"
    return None


def score_test(test_key, raw, sex, age):
    n = norms_data.NORMS[test_key]
    if raw is None:
        return None

    if test_key == "anthropometry":
        ref, note = get_anthropometry_reference(sex, age)
        return {
            "key": test_key, "label": n["label"], "dimension": n["dimension"], "unit": n["unit"],
            "raw": raw, "reference": ref, "pct": None, "pct_capped": False, "band": "not scored",
            "note": note, "source": n["source"], "context": None, "kind": "context",
        }

    ref, note = norms_data.get_reference(test_key, sex, age)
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
    context = get_secondary_context(test_key, sex, age) if test_key in (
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


def render_result(r):
    with st.container(border=True):
        top = st.columns([3, 1])
        with top[0]:
            st.markdown(f"**{r['label']}**  \n*{r['dimension']}*")
        with top[1]:
            if r["kind"] == "placeholder":
                render_badge("⚠ PLACEHOLDER — non-peer-reviewed", "#b03a2e")
            elif r["kind"] == "criterion":
                render_badge("CRITERION — not a percentile", "#5b6b8c")
            elif r["kind"] == "context":
                render_badge("context only — not scored", "#888888")

        cols = st.columns([1, 1, 1, 1])
        with cols[0]:
            st.caption("Raw")
            st.markdown(f"### {r['raw']:.1f} {r['unit']}")
        with cols[1]:
            st.caption("Reference")
            st.markdown(f"### {r['reference']:.1f} {r['unit']}" if r["reference"] is not None else "### —")
        if r["pct"] is not None:
            pct_label = f"≥{r['pct']:.0f}%" if r["pct_capped"] else f"{r['pct']:.0f}%"
            with cols[2]:
                st.caption("% of reference" if r["kind"] != "criterion" else "% of threshold (closeness)")
                st.markdown(f"### {pct_label}")
            with cols[3]:
                st.caption("Band")
                render_badge(r["band"], BAND_COLORS.get(r["band"], "#888888"))
            st.progress(min(r["pct"], 150) / 150)
            if r["pct_capped"]:
                st.caption(f"Capped at {LOWER_DIRECTION_CAP:.0f}% — beyond this the raw ratio is no longer "
                           f"a meaningful measurement (fewer-is-better tests are unbounded as the raw value nears zero).")
        else:
            with cols[2]:
                st.caption("Score")
                st.markdown("### n/a")

        st.caption(f"Source: {r['source']}")
        if r["note"]:
            st.caption(f"⚠ {r['note']}")
        if r["context"]:
            st.caption(f"For context (not used for scoring): {r['context']}")


st.title("Taekwondo Talent Profile Tool")
st.caption("Youth taekwondo talent identification — field-test battery scored against normative references.")

st.header("Athlete information")
c1, c2, c3, c4, c5 = st.columns(5)
age = c1.number_input("Age (years)", min_value=6, max_value=40, value=14, step=1)
sex = c2.selectbox("Sex", ["Male", "Female"])
weight = c3.number_input("Weight (kg)", min_value=0.0, value=None, step=0.5, placeholder="kg")
height = c4.number_input("Height (cm)", min_value=0.0, value=None, step=0.5, placeholder="cm")
experience = c5.selectbox("Experience level", ["Beginner", "Intermediate", "Advanced"])

st.divider()

st.header("Field tests")
st.caption("Leave any test blank to skip it.")

st.subheader("Anthropometry")
st.caption("Computed automatically from weight/height above (BMI, kg/m²).")
test_info_popover(st, "anthropometry")

st.subheader("Speed")
tc = st.columns(3)
tapping = tc[0].number_input("Tapping frequency (Hz)", min_value=0.0, value=None, step=0.1, placeholder="Hz")
test_info_popover(tc[0], "tapping")

st.subheader("Explosive strength")
ec = st.columns(3)
broad_jump = ec[0].number_input("Standing broad jump (cm)", min_value=0.0, value=None, step=1.0, placeholder="cm")
test_info_popover(ec[0], "broad_jump")
vertical_jump = ec[1].number_input("Vertical jump (cm)", min_value=0.0, value=None, step=1.0, placeholder="cm")
test_info_popover(ec[1], "vertical_jump")

st.subheader("Flexibility")
fc = st.columns(3)
sit_reach = fc[0].number_input("Sit-and-reach (cm)", min_value=-20.0, value=None, step=0.5, placeholder="cm")
test_info_popover(fc[0], "sit_reach")

st.subheader("Strength endurance")
sc = st.columns(3)
sit_ups = sc[0].number_input("Sit-ups, 40 s (reps)", min_value=0, value=None, step=1, placeholder="reps")
test_info_popover(sc[0], "sit_ups_40")
push_ups = sc[1].number_input("Push-ups, 40 s (reps)", min_value=0, value=None, step=1, placeholder="reps")
test_info_popover(sc[1], "push_ups_40")
squats = sc[2].number_input("Squats, 60 s (reps)", min_value=0, value=None, step=1, placeholder="reps")
test_info_popover(sc[2], "squats_60")

st.subheader("Balance")
bc = st.columns(3)
flamingo = bc[0].number_input("Flamingo balance (falls / 60 s)", min_value=0, value=None, step=1, placeholder="falls")
test_info_popover(bc[0], "flamingo_balance")

st.subheader("Endurance")
yc = st.columns(3)
yoyo_level = yc[0].selectbox(
    "Yo-Yo IR1 — level reached (Level.Shuttle, as on the recording sheet)",
    ["-- not tested --"] + yoyo_table.LEVELS,
)
test_info_popover(yc[0], "yoyo_vo2max")

st.divider()
compute = st.button("Compute profile", type="primary")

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
    if v["yoyo_level"] != "-- not tested --":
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
        r = score_test(key, raw, v["sex"], v["age"])
        if r is not None:
            results.append(r)

    st.header("Results")
    if not results:
        st.info("No tests entered yet — fill in at least one field test above and press Compute.")
    else:
        for dim in DIMENSION_ORDER:
            dim_results = [r for r in results if r["dimension"] == dim]
            if not dim_results:
                continue
            st.subheader(dim)
            for r in dim_results:
                render_result(r)

        dim_scores = {}
        for r in results:
            if r["dimension"] == "Anthropometry" or r["pct"] is None:
                continue
            dim_scores.setdefault(r["dimension"], []).append(r["pct"])

        if dim_scores:
            st.header("Performance profile")
            st.caption("Points are colored by performance band (same scale as the test cards above), "
                       "not just position on the chart.")
            dims = list(dim_scores.keys())
            vals = [statistics.mean(dim_scores[d]) for d in dims]
            point_colors = [BAND_COLORS.get(norms_data.band(v), "#888888") for v in vals]
            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=vals + [vals[0]], theta=dims + [dims[0]], fill="toself", name="Profile",
                line=dict(color="#5b6b8c"),
                marker=dict(color=point_colors + [point_colors[0]], size=11, line=dict(color="white", width=1)),
            ))
            fig.add_trace(go.Scatterpolar(r=[100] * (len(dims) + 1), theta=dims + [dims[0]],
                                           line=dict(dash="dot", color="gray"), name="Reference (100%)"))
            fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, max(150, max(vals) + 10)])),
                               showlegend=True, height=450)
            st.plotly_chart(fig, use_container_width=True)
            legend_items = "  ".join(
                f"<span style='background:{c};color:white;padding:1px 8px;border-radius:8px;"
                f"font-size:0.75em;margin-right:4px;'>{b}</span>"
                for b, c in BAND_COLORS.items() if b != "not scored"
            )
            st.markdown(legend_items, unsafe_allow_html=True)

        lines = []
        lines.append("TAEKWONDO TALENT PROFILE REPORT")
        lines.append(f"Generated: {date.today().isoformat()}")
        lines.append("")
        lines.append("ATHLETE")
        lines.append(f"  Age: {v['age']}   Sex: {v['sex']}   Experience: {v['experience']}")
        if v["weight"] and v["height"]:
            lines.append(f"  Weight: {v['weight']} kg   Height: {v['height']} cm")
        lines.append("")
        lines.append("TEST RESULTS")
        for r in results:
            lines.append(f"- {r['label']} ({r['dimension']})")
            lines.append(f"    Raw: {r['raw']:.1f} {r['unit']}")
            if r["reference"] is not None:
                lines.append(f"    Reference: {r['reference']:.1f} {r['unit']}  |  Source: {r['source']}")
            if r["pct"] is not None:
                pct_label = f"≥{r['pct']:.0f}%" if r["pct_capped"] else f"{r['pct']:.0f}%"
                lines.append(f"    Score: {pct_label} ({r['band']})")
            if r["note"]:
                lines.append(f"    Note: {r['note']}")
            if r["context"]:
                lines.append(f"    Context (not scored): {r['context']}")
        if dim_scores:
            lines.append("")
            lines.append("DIMENSION SUMMARY (excludes anthropometry)")
            for d in dims:
                lines.append(f"  {d}: {statistics.mean(dim_scores[d]):.0f}%")

        report_text = "\n".join(lines)
        st.download_button("Download report (.txt)", data=report_text,
                            file_name=f"talent_profile_{date.today().isoformat()}.txt", mime="text/plain")
