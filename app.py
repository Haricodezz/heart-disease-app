"""
app.py
------
Heart Disease Prediction – Streamlit Frontend
Imports the backend predictor module; contains NO prediction logic itself.
"""

import streamlit as st
from predictor import predict_heart_disease, get_valid_options

# ── Page configuration ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Heart Disease Predictor",
    page_icon="🫀",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&display=swap');

  /* ── Global ── */
  html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

  .stApp {
    background: linear-gradient(145deg, #0f0c1a 0%, #1a0e2e 50%, #0d1a2e 100%);
    min-height: 100vh;
  }

  /* ── Hero header ── */
  .hero {
    text-align: center;
    padding: 2.5rem 0 1.5rem;
  }
  .hero-icon {
    font-size: 3.5rem;
    line-height: 1;
    animation: pulse 2s ease-in-out infinite;
  }
  @keyframes pulse {
    0%, 100% { transform: scale(1);   opacity: 1; }
    50%       { transform: scale(1.1); opacity: 0.85; }
  }
  .hero h1 {
    font-family: 'DM Serif Display', serif;
    font-size: 2.6rem;
    color: #f0e6ff;
    margin: 0.4rem 0 0.2rem;
    letter-spacing: -0.5px;
  }
  .hero p {
    color: #9b8bbf;
    font-size: 1rem;
    font-weight: 300;
    margin: 0;
  }

  /* ── Section labels ── */
  .section-label {
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #7c5cbf;
    margin: 1.6rem 0 0.5rem;
    padding-left: 2px;
  }

  /* ── Card wrapper ── */
  .card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 1.6rem 1.8rem;
    backdrop-filter: blur(12px);
    margin-bottom: 1rem;
  }

  /* ── Streamlit widget overrides ── */
  label { color: #c5b8e8 !important; font-size: 0.88rem !important; font-weight: 500 !important; }

  div[data-baseweb="select"] > div,
  div[data-baseweb="input"]  > div input {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 10px !important;
    color: #f0e6ff !important;
  }
  div[data-baseweb="select"] svg { fill: #9b8bbf !important; }

  /* ── Predict button ── */
  div[data-testid="stButton"] > button {
    width: 100%;
    padding: 0.85rem 0;
    margin-top: 1.2rem;
    background: linear-gradient(135deg, #7c3aed, #4f46e5);
    border: none;
    border-radius: 12px;
    color: #fff;
    font-family: 'DM Sans', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    letter-spacing: 0.5px;
    cursor: pointer;
    transition: all 0.25s ease;
    box-shadow: 0 4px 24px rgba(124,58,237,0.35);
  }
  div[data-testid="stButton"] > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(124,58,237,0.55);
  }

  /* ── Result cards ── */
  .result-high {
    background: linear-gradient(135deg, rgba(220,38,38,0.18), rgba(239,68,68,0.08));
    border: 1px solid rgba(239,68,68,0.4);
    border-radius: 16px;
    padding: 1.8rem;
    text-align: center;
    margin-top: 1rem;
  }
  .result-low {
    background: linear-gradient(135deg, rgba(16,185,129,0.18), rgba(52,211,153,0.08));
    border: 1px solid rgba(52,211,153,0.4);
    border-radius: 16px;
    padding: 1.8rem;
    text-align: center;
    margin-top: 1rem;
  }
  .result-icon { font-size: 2.8rem; margin-bottom: 0.5rem; }
  .result-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.8rem;
    margin: 0.25rem 0;
  }
  .result-high .result-title { color: #fca5a5; }
  .result-low  .result-title { color: #6ee7b7; }
  .result-sub {
    font-size: 0.9rem;
    font-weight: 300;
    color: #9b8bbf;
    margin: 0;
  }
  .confidence-bar-wrap {
    margin-top: 1rem;
    background: rgba(255,255,255,0.06);
    border-radius: 99px;
    height: 8px;
    overflow: hidden;
  }
  .confidence-bar-inner {
    height: 100%;
    border-radius: 99px;
    transition: width 0.6s ease;
  }
  .bar-high { background: linear-gradient(90deg, #ef4444, #f87171); }
  .bar-low  { background: linear-gradient(90deg, #10b981, #34d399); }
  .confidence-text {
    font-size: 0.8rem;
    color: #9b8bbf;
    margin-top: 0.4rem;
    text-align: right;
  }

  /* ── Divider ── */
  hr { border-color: rgba(255,255,255,0.07) !important; }

  /* ── Footer ── */
  .footer {
    text-align: center;
    color: #5a4d73;
    font-size: 0.78rem;
    padding: 1.5rem 0 0.5rem;
  }
  .footer a { color: #7c5cbf; text-decoration: none; }
</style>
""", unsafe_allow_html=True)


# ── Fetch valid options from backend ──────────────────────────────────────────
@st.cache_resource
def fetch_options():
    """Cache encoder options so they're only loaded once."""
    return get_valid_options()


options = fetch_options()

# ── Friendly display labels for categorical values ────────────────────────────
CHEST_PAIN_LABELS = {
    "ASY": "ASY – Asymptomatic",
    "ATA": "ATA – Atypical Angina",
    "NAP": "NAP – Non-Anginal Pain",
    "TA":  "TA  – Typical Angina",
}
RESTINGECG_LABELS = {
    "Normal": "Normal",
    "LVH":    "LVH – Left Ventricular Hypertrophy",
    "ST":     "ST  – ST-T Wave Abnormality",
}
SEX_LABELS            = {"M": "M – Male",   "F": "F – Female"}
EXERCISE_ANGINA_LABELS = {"N": "No",         "Y": "Yes"}
ST_SLOPE_LABELS       = {"Down": "Down",     "Flat": "Flat",  "Up": "Up"}
FASTING_BS_LABELS     = {0: "0 – ≤ 120 mg/dL", 1: "1 – > 120 mg/dL"}


def display_label(mapping: dict, raw_options: list) -> list:
    """Map raw encoder classes to friendly display strings."""
    return [mapping.get(v, str(v)) for v in raw_options]


def reverse_map(mapping: dict, display_value: str):
    """Reverse a display label back to the raw value."""
    for raw, display in mapping.items():
        if display == display_value:
            return raw
    return display_value


# ══════════════════════════════════════════════════════════════════════════════
# UI
# ══════════════════════════════════════════════════════════════════════════════

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-icon">🫀</div>
  <h1>Heart Disease Predictor</h1>
  <p>Enter patient vitals below to assess cardiovascular risk</p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ── Form ──────────────────────────────────────────────────────────────────────
with st.form("patient_form"):

    # ── Demographics ──────────────────────────────────────────────────────────
    st.markdown('<div class="section-label">👤 Demographics</div>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)

    with col1:
        age = st.number_input(
            "Age (years)",
            min_value=1, max_value=120, value=50, step=1,
            help="Patient age in years",
        )

    with col2:
        sex_display  = st.selectbox(
            "Biological Sex",
            options=display_label(SEX_LABELS, options["Sex"]),
            help="Biological sex of the patient",
        )
        sex = reverse_map(SEX_LABELS, sex_display)

    # ── Cardiac Symptoms ──────────────────────────────────────────────────────
    st.markdown('<div class="section-label">❤️ Cardiac Symptoms</div>', unsafe_allow_html=True)
    col3, col4 = st.columns(2)

    with col3:
        chest_display = st.selectbox(
            "Chest Pain Type",
            options=display_label(CHEST_PAIN_LABELS, options["ChestPainType"]),
            help="ASY = Asymptomatic, ATA = Atypical Angina, NAP = Non-Anginal Pain, TA = Typical Angina",
        )
        chest_pain = reverse_map(CHEST_PAIN_LABELS, chest_display)

    with col4:
        exercise_display = st.selectbox(
            "Exercise-Induced Angina",
            options=display_label(EXERCISE_ANGINA_LABELS, options["ExerciseAngina"]),
            help="Chest pain triggered by physical activity",
        )
        exercise_angina = reverse_map(EXERCISE_ANGINA_LABELS, exercise_display)

    col5, col6 = st.columns(2)

    with col5:
        oldpeak = st.number_input(
            "Oldpeak (ST depression)",
            min_value=-3.0, max_value=7.0, value=0.0, step=0.1, format="%.1f",
            help="ST depression induced by exercise relative to rest",
        )

    with col6:
        st_slope_display = st.selectbox(
            "ST Slope",
            options=display_label(ST_SLOPE_LABELS, options["ST_Slope"]),
            help="Slope of the peak exercise ST segment",
        )
        st_slope = reverse_map(ST_SLOPE_LABELS, st_slope_display)

    # ── Vitals ────────────────────────────────────────────────────────────────
    st.markdown('<div class="section-label">🩺 Vitals & Blood Work</div>', unsafe_allow_html=True)
    col7, col8 = st.columns(2)

    with col7:
        resting_bp = st.number_input(
            "Resting Blood Pressure (mmHg)",
            min_value=50, max_value=250, value=120, step=1,
        )

    with col8:
        cholesterol = st.number_input(
            "Serum Cholesterol (mg/dL)",
            min_value=0, max_value=700, value=200, step=1,
        )

    col9, col10 = st.columns(2)

    with col9:
        fasting_display = st.selectbox(
            "Fasting Blood Sugar",
            options=display_label(FASTING_BS_LABELS, [0, 1]),
            help="Is fasting blood sugar > 120 mg/dL?",
        )
        fasting_bs = reverse_map(FASTING_BS_LABELS, fasting_display)   # returns int (0 or 1)

    with col10:
        max_hr = st.number_input(
            "Max Heart Rate Achieved (bpm)",
            min_value=50, max_value=220, value=150, step=1,
        )

    # ── ECG ───────────────────────────────────────────────────────────────────
    st.markdown('<div class="section-label">📈 ECG</div>', unsafe_allow_html=True)
    ecg_display = st.selectbox(
        "Resting ECG Results",
        options=display_label(RESTINGECG_LABELS, options["RestingECG"]),
        help="Resting electrocardiographic measurement",
    )
    resting_ecg = reverse_map(RESTINGECG_LABELS, ecg_display)

    # ── Submit ────────────────────────────────────────────────────────────────
    submitted = st.form_submit_button("🔍  Predict Heart Disease Risk")


# ── Prediction Result ─────────────────────────────────────────────────────────
if submitted:
    patient_data = {
        "Age":            age,
        "Sex":            sex,
        "ChestPainType":  chest_pain,
        "RestingBP":      resting_bp,
        "Cholesterol":    cholesterol,
        "FastingBS":      fasting_bs,
        "RestingECG":     resting_ecg,
        "MaxHR":          max_hr,
        "ExerciseAngina": exercise_angina,
        "Oldpeak":        oldpeak,
        "ST_Slope":       st_slope,
    }

    try:
        with st.spinner("Analysing patient data…"):
            result = predict_heart_disease(patient_data)

        pct    = int(result["risk_score"] * 100)
        conf   = int(result["probability"] * 100)
        is_high = result["prediction"] == 1

        if is_high:
            bar_class = "bar-high"
            card_class = "result-high"
            icon  = "⚠️"
            title = "Heart Disease Risk Detected"
            sub   = "The model indicates elevated cardiovascular risk. Please consult a cardiologist."
        else:
            bar_class = "bar-low"
            card_class = "result-low"
            icon  = "✅"
            title = "No Heart Disease Risk"
            sub   = "The model indicates low cardiovascular risk. Continue healthy habits."

        st.markdown(f"""
        <div class="{card_class}">
          <div class="result-icon">{icon}</div>
          <div class="result-title">{title}</div>
          <p class="result-sub">{sub}</p>
          <div class="confidence-bar-wrap">
            <div class="confidence-bar-inner {bar_class}" style="width:{pct}%"></div>
          </div>
          <div class="confidence-text">Risk score: {pct}% &nbsp;·&nbsp; Model confidence: {conf}%</div>
        </div>
        """, unsafe_allow_html=True)

        # Detail expander
        with st.expander("📋  View full prediction details"):
            st.json({
                "prediction_code":   result["prediction"],
                "label":             result["label"],
                "risk_score_pct":    f"{pct}%",
                "model_confidence":  f"{conf}%",
                "input_features":    patient_data,
            })

    except ValueError as e:
        st.error(f"❌ Input error: {e}")
    except Exception as e:
        st.error(f"❌ Unexpected error: {e}")



