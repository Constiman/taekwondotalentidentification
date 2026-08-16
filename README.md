# taekwondotalentidentification

Taekwondo Talent Profile Tool — a single-page Streamlit app for a bachelor thesis in sport science (youth taekwondo talent identification). Enter an athlete's info and field-test results; the tool scores each test against a normative reference and shows a performance profile.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Files

- `app.py` — the Streamlit app
- `norms_data.py` — reference/norm data and scoring logic
- `yoyo_table.py` — Yo-Yo IR1 level.shuttle → distance/VO2max lookup
