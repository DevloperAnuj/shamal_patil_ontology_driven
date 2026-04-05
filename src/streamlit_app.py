"""
Streamlit UI – Ontology-Driven Diabetes Risk Assessment
---------------------------------------------------------
Run with:
    streamlit run src/streamlit_app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

from src.inference_engine import predict
from src.ontology_utils import reload_ontology, list_classes, infer_from_ontology, RULES
from src.fuzzy_risk import compute_fuzzy_risk

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Diabetes Risk Assessment",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    .main-header {
        font-size: 2rem; font-weight: 700;
        background: linear-gradient(90deg, #1a73e8, #0d47a1);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }
    .sub-header { color: #666; font-size: 0.95rem; margin-top: -6px; }
    .risk-high { color: #c62828; font-size: 1.6rem; font-weight: 700; }
    .risk-low  { color: #2e7d32; font-size: 1.6rem; font-weight: 700; }
    .tag {
        display: inline-block; padding: 3px 10px; border-radius: 12px;
        font-size: 0.78rem; font-weight: 600; margin: 2px;
    }
    .tag-high { background: #fce8e8; color: #c62828; }
    .tag-med  { background: #fff3e0; color: #e65100; }
    .tag-low  { background: #e8f5e9; color: #2e7d32; }
    .rec-box  {
        background: #f0f7ff; border-left: 4px solid #1a73e8;
        border-radius: 0 8px 8px 0; padding: 0.85rem 1rem;
        font-size: 0.88rem; line-height: 1.7; margin-bottom: 6px;
        color: #1a1a2e;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Helpers ───────────────────────────────────────────────────────────────────

def _trapmf(x, a, b, c, d):
    return np.clip(np.minimum((x - a) / (b - a + 1e-9), (d - x) / (d - c + 1e-9)), 0, 1)

def _trimf(x, a, b, c):
    return np.clip(np.minimum((x - a) / (b - a + 1e-9), (c - x) / (c - b + 1e-9)), 0, 1)


def gauge_chart(value: float, title: str, color: str) -> go.Figure:
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=round(value * 100, 1),
            number={"suffix": "%", "font": {"size": 28}},
            title={"text": title, "font": {"size": 14}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1},
                "bar": {"color": color},
                "steps": [
                    {"range": [0, 35],   "color": "#e8f5e9"},
                    {"range": [35, 65],  "color": "#fff3e0"},
                    {"range": [65, 100], "color": "#fce8e8"},
                ],
                "threshold": {
                    "line": {"color": "#333", "width": 2},
                    "thickness": 0.75,
                    "value": value * 100,
                },
            },
        )
    )
    fig.update_layout(height=220, margin=dict(t=40, b=10, l=20, r=20))
    return fig


def glucose_membership_chart(glucose: float) -> go.Figure:
    g_x = np.linspace(60, 300, 300)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=g_x, y=_trapmf(g_x, 60, 60, 90, 100),
                             name="Low",    line=dict(color="#2196F3", dash="dot")))
    fig.add_trace(go.Scatter(x=g_x, y=_trimf(g_x, 90, 100, 126),
                             name="Normal", line=dict(color="#4CAF50")))
    fig.add_trace(go.Scatter(x=g_x, y=_trapmf(g_x, 100, 126, 300, 300),
                             name="High",   line=dict(color="#F44336")))
    fig.add_vline(x=glucose, line_width=2, line_dash="solid",
                  line_color="#333", annotation_text=f"  {glucose} mg/dL")
    fig.update_layout(
        title="Glucose Fuzzy Membership",
        xaxis_title="Fasting Glucose (mg/dL)",
        yaxis_title="Membership Degree",
        yaxis_range=[0, 1.1], height=260,
        margin=dict(t=40, b=30, l=40, r=20),
        legend=dict(font=dict(size=10)),
    )
    return fig


def hba1c_membership_chart(hba1c: float) -> go.Figure:
    h_x = np.linspace(4.0, 14.0, 300)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=h_x, y=_trapmf(h_x, 4.0, 4.0, 5.5, 5.7),
                             name="Normal",   line=dict(color="#4CAF50")))
    fig.add_trace(go.Scatter(x=h_x, y=_trimf(h_x, 5.5, 6.0, 6.5),
                             name="Elevated", line=dict(color="#FF9800")))
    fig.add_trace(go.Scatter(x=h_x, y=_trapmf(h_x, 6.0, 6.5, 14.0, 14.0),
                             name="High",     line=dict(color="#F44336")))
    fig.add_vline(x=hba1c, line_width=2, line_color="#333",
                  annotation_text=f"  {hba1c}%")
    fig.update_layout(
        title="HbA1c Fuzzy Membership",
        xaxis_title="HbA1c (%)",
        yaxis_title="Membership Degree",
        yaxis_range=[0, 1.1], height=260,
        margin=dict(t=40, b=30, l=40, r=20),
        legend=dict(font=dict(size=10)),
    )
    return fig


def risk_breakdown_chart(result: dict) -> go.Figure:
    labels = ["ML Probability", "Fuzzy Risk", "Ontology Score"]
    values = [result["risk_probability"], result["fuzzy_risk_score"], result["onto_risk_score"]]
    fig = go.Figure(go.Bar(
        x=labels, y=values,
        marker_color=["#1a73e8", "#ff9800", "#4caf50"],
        text=[f"{v:.1%}" for v in values],
        textposition="outside",
    ))
    fig.update_layout(
        title="Risk Score Breakdown",
        yaxis=dict(range=[0, 1.15], tickformat=".0%"),
        height=280, margin=dict(t=40, b=20, l=40, r=20),
        showlegend=False,
    )
    return fig


def get_tag_html(label: str) -> str:
    cls = {"low": "tag-low", "medium": "tag-med", "high": "tag-high"}.get(label, "tag-med")
    return f'<span class="tag {cls}">{label.upper()}</span>'


# ── Sidebar – Patient Input ───────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### 🩺 Patient Data")
    st.markdown("---")

    age             = st.slider("Age (years)", 20, 90, 55)
    bmi             = st.slider("BMI (kg/m²)", 16.0, 50.0, 28.5, step=0.1)
    fasting_glucose = st.slider("Fasting Glucose (mg/dL)", 60, 300, 130)
    hba1c           = st.slider("HbA1c (%)", 4.0, 14.0, 7.2, step=0.1)

    st.markdown("---")
    family_history = st.radio("Family History of Diabetes", ["No", "Yes"], horizontal=True)
    hypertension   = st.radio("Hypertension", ["No", "Yes"], horizontal=True)

    st.markdown("---")
    predict_btn = st.button("Assess Risk", type="primary", use_container_width=True)

    st.markdown("---")
    st.markdown("#### Ontology Control")
    if st.button("Reload Ontology", use_container_width=True):
        st.success(reload_ontology())

    # ── Model status indicator ────────────────────────────────────────────
    st.markdown("---")
    _model_path  = Path(__file__).resolve().parent.parent / "models" / "diabetes_best_model.pkl"
    _scaler_path = Path(__file__).resolve().parent.parent / "models" / "scaler.pkl"
    _model_ready = _model_path.exists() and _scaler_path.exists()

    if _model_ready:
        st.success("ML Model: loaded")
    else:
        st.warning(
            "ML Model: **not found**\n\n"
            "Results use rule-based fallback (ontology + fuzzy only).\n\n"
            "Train in Colab → download `diabetes_best_model.pkl` + `scaler.pkl` → place in `models/`."
        )


# Build patient dict used across tabs
patient = {
    "age": float(age),
    "bmi": float(bmi),
    "fasting_glucose": float(fasting_glucose),
    "hba1c": float(hba1c),
    "family_history": 1 if family_history == "Yes" else 0,
    "hypertension": 1 if hypertension == "Yes" else 0,
}

# ── Main Page ─────────────────────────────────────────────────────────────────

st.markdown('<p class="main-header">Diabetes Risk Assessment</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="sub-header">Ontology reasoning · Fuzzy logic · Machine learning</p>',
    unsafe_allow_html=True,
)
st.markdown("")

tab_pred, tab_fuzzy, tab_onto, tab_explore = st.tabs(
    ["Prediction", "Fuzzy Analysis", "Ontology Explorer", "Dataset Explorer"]
)

# ─────────────────────────────────────────────────────────────────────────────
# TAB 1: Prediction
# ─────────────────────────────────────────────────────────────────────────────
with tab_pred:
    if not predict_btn:
        st.info("Set patient values in the sidebar and click **Assess Risk** to run the full inference pipeline.")
    else:
        if not _model_ready:
            st.warning(
                "No trained ML model found in `models/`. "
                "Showing **fallback prediction** — risk score is computed from "
                "ontology (60%) + fuzzy logic (40%) only, not a trained classifier. "
                "Train the model in Google Colab and place the `.pkl` files in `models/` for real ML results."
            )

        with st.spinner("Running inference..."):
            try:
                result = predict(patient)
            except Exception as exc:
                st.error(f"Prediction error: {exc}")
                st.stop()

        is_high      = result["risk_class"] == 1
        verdict_text = "HIGH RISK" if is_high else "LOW RISK"
        verdict_icon = "⚠️" if is_high else "✅"
        vclass       = "risk-high" if is_high else "risk-low"

        st.markdown(
            f'<div style="text-align:center;padding:1rem 0">'
            f'<div class="{vclass}">{verdict_icon} {verdict_text}</div>'
            f'<div style="color:#888;font-size:0.9rem;margin-top:4px">'
            f'Ontology class: <b>{result["onto_risk_class"]}</b> · '
            f'Rule fired: <b>{result["onto_rule_fired"]}</b>'
            f'</div></div>',
            unsafe_allow_html=True,
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            color = "#e53935" if result["risk_probability"] > 0.5 else "#43a047"
            ml_title = "ML Probability" if _model_ready else "Risk Score (fallback)"
            st.plotly_chart(
                gauge_chart(result["risk_probability"], ml_title, color),
                key="gauge_ml",
            )
        with col2:
            fcolor = {"high": "#e53935", "medium": "#fb8c00", "low": "#43a047"}[result["fuzzy_risk_label"]]
            st.plotly_chart(
                gauge_chart(result["fuzzy_risk_score"], "Fuzzy Risk Score", fcolor),
                key="gauge_fuzzy",
            )
        with col3:
            ocolor = "#e53935" if result["onto_high_risk_flag"] else "#43a047"
            st.plotly_chart(
                gauge_chart(result["onto_risk_score"], "Ontology Risk Score", ocolor),
                key="gauge_onto",
            )

        st.plotly_chart(risk_breakdown_chart(result), key="bar_breakdown")

        col_t, col_r = st.columns([1, 2])
        with col_t:
            st.markdown("**Suggested Treatments**")
            for t in result["onto_treatments"]:
                st.markdown(f"- {t}")
            st.markdown(
                f"**Fuzzy Risk** {get_tag_html(result['fuzzy_risk_label'])}",
                unsafe_allow_html=True,
            )
        with col_r:
            st.markdown("**Clinical Recommendation**")
            for seg in result["recommendation"].split(" | "):
                st.markdown(f'<div class="rec-box">{seg}</div>', unsafe_allow_html=True)

        with st.expander("Raw prediction output (JSON)"):
            st.json(result)

# ─────────────────────────────────────────────────────────────────────────────
# TAB 2: Fuzzy Analysis
# ─────────────────────────────────────────────────────────────────────────────
with tab_fuzzy:
    st.subheader("Fuzzy Inference System")
    st.markdown(
        "Explore how glucose and HbA1c map to risk scores using the Mamdani FIS. "
        "The cross marker shows the current sidebar patient."
    )

    fuzzy_result = compute_fuzzy_risk(fasting_glucose, hba1c)

    col_a, col_b = st.columns(2)
    with col_a:
        st.plotly_chart(glucose_membership_chart(fasting_glucose), key="fuzzy_glucose_mf")
    with col_b:
        st.plotly_chart(hba1c_membership_chart(hba1c), key="fuzzy_hba1c_mf")

    st.markdown("#### Fuzzy Risk Heat Map (Glucose × HbA1c)")
    g_vals = np.arange(70, 281, 10, dtype=float)
    h_vals = np.arange(4.5, 10.1, 0.25)
    Z = np.zeros((len(h_vals), len(g_vals)))
    for i, h in enumerate(h_vals):
        for j, g in enumerate(g_vals):
            Z[i, j] = compute_fuzzy_risk(float(g), float(h))["fuzzy_risk_score"]

    fig_hm = px.imshow(
        Z, x=g_vals, y=h_vals,
        color_continuous_scale="RdYlGn_r", aspect="auto",
        labels=dict(x="Fasting Glucose (mg/dL)", y="HbA1c (%)", color="Fuzzy Risk"),
        zmin=0, zmax=1,
    )
    fig_hm.add_scatter(
        x=[fasting_glucose], y=[hba1c], mode="markers",
        marker=dict(size=14, color="white", symbol="cross", line=dict(width=2, color="#333")),
        name="Current patient", showlegend=True,
    )
    fig_hm.update_layout(height=380, margin=dict(t=20, b=30))
    st.plotly_chart(fig_hm, key="fuzzy_heatmap")

    st.markdown(
        f"**Current fuzzy score:** `{fuzzy_result['fuzzy_risk_score']:.4f}` "
        f"→ {get_tag_html(fuzzy_result['fuzzy_risk_label'])}",
        unsafe_allow_html=True,
    )

# ─────────────────────────────────────────────────────────────────────────────
# TAB 3: Ontology Explorer
# ─────────────────────────────────────────────────────────────────────────────
with tab_onto:
    st.subheader("Ontology Knowledge Base")

    col_l, col_r = st.columns(2)

    with col_l:
        st.markdown("#### OWL Classes")
        classes = list_classes()
        fallback = ["Patient", "LabResult", "RiskFactor", "HighRisk",
                    "ObesityRisk", "ModerateRisk", "Treatment", "Symptom"]
        for c in (classes if classes else fallback):
            st.markdown(f"- `{c}`")
        if not classes:
            st.caption("_(owlready2 running in rule-only mode on this path)_")

        st.markdown("#### Active SWRL Rules")
        for rule in RULES:
            with st.expander(f"**{rule['name']}**"):
                st.markdown(rule["description"])
                st.markdown(f"**Flag value:** `{rule['flag']}`")

    with col_r:
        st.markdown("#### Live Inference – Current Patient")
        onto_res = infer_from_ontology(patient)

        st.table(pd.DataFrame({
            "Property": ["Risk Class", "High Risk Flag", "Ontology Risk Score",
                         "Rule Fired", "Recommended Treatments"],
            "Value": [
                onto_res["onto_risk_class"],
                "Yes" if onto_res["onto_high_risk_flag"] else "No",
                f"{onto_res['onto_risk_score']:.4f}",
                onto_res["onto_rule_fired"],
                ", ".join(onto_res["onto_treatments"]),
            ],
        }))

        st.markdown("#### Treatment Map")
        treatment_map = {
            "HighRisk (HbA1c > 9)": ["Insulin Therapy", "Metformin"],
            "HighRisk":             ["Metformin", "Lifestyle Modification"],
            "ObesityRisk":          ["GLP-1 Receptor Agonist", "Lifestyle Modification"],
            "ModerateRisk":         ["Lifestyle Modification", "Metformin"],
            "LowRisk":              ["Lifestyle Modification"],
        }
        for rc, treats in treatment_map.items():
            bold = "**" if rc.startswith(onto_res["onto_risk_class"]) else ""
            st.markdown(f"{bold}`{rc}` → {', '.join(treats)}{bold}")

        st.markdown("---")
        st.markdown("Update `ontology/diabetes_ontology.owl` in Protégé, then:")
        if st.button("Reload Ontology Now", key="onto_reload_btn"):
            st.success(reload_ontology())

# ─────────────────────────────────────────────────────────────────────────────
# TAB 4: Dataset Explorer
# ─────────────────────────────────────────────────────────────────────────────
with tab_explore:
    st.subheader("Mock Dataset Explorer")

    data_path = Path(__file__).resolve().parent.parent / "data" / "mock_diabetes_data.csv"
    if not data_path.exists():
        st.warning("Dataset not found. Run `python src/mock_data_generator.py` first.")
    else:
        df = pd.read_csv(data_path)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Patients", len(df))
        c2.metric("Positive (risk=1)", f"{df['risk'].mean():.1%}")
        c3.metric("Mean HbA1c", f"{df['hba1c'].mean():.2f}%")
        c4.metric("Mean BMI", f"{df['bmi'].mean():.1f}")

        num_cols = ["age", "bmi", "fasting_glucose", "hba1c", "onto_risk_score", "true_risk_continuous"]

        cx, cy = st.columns(2)
        with cx:
            x_axis = st.selectbox("X axis", num_cols, index=3)
        with cy:
            y_axis = st.selectbox("Y axis", num_cols, index=1)

        fig_scatter = px.scatter(
            df, x=x_axis, y=y_axis,
            color=df["risk"].map({0: "Low", 1: "High"}),
            color_discrete_map={"High": "#e53935", "Low": "#43a047"},
            opacity=0.55, height=380,
            labels={"color": "Risk"},
            title=f"{x_axis} vs {y_axis}",
        )
        if x_axis in ("fasting_glucose", "hba1c"):
            marker_x = patient[x_axis] if x_axis in patient else None
            if marker_x is not None:
                fig_scatter.add_vline(
                    x=marker_x, line_dash="dot", line_color="#1a73e8",
                    annotation_text="Current patient",
                )
        st.plotly_chart(fig_scatter, key="explore_scatter")

        st.markdown("#### Feature Distributions")
        feat = st.selectbox("Feature", num_cols, key="hist_feat")
        fig_hist = px.histogram(
            df, x=feat,
            color=df["risk"].map({0: "Low", 1: "High"}),
            color_discrete_map={"High": "#e53935", "Low": "#43a047"},
            nbins=40, barmode="overlay", opacity=0.65,
            height=300, labels={"color": "Risk"},
        )
        st.plotly_chart(fig_hist, key="explore_hist")

        with st.expander("Correlation heatmap"):
            corr = df[num_cols + ["risk"]].corr()
            fig_corr = px.imshow(
                corr, text_auto=".2f", color_continuous_scale="RdBu_r",
                zmin=-1, zmax=1, height=450,
            )
            st.plotly_chart(fig_corr, key="explore_corr")

        with st.expander("Raw data sample"):
            st.dataframe(df.head(50))

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    '<div style="text-align:center;color:#aaa;font-size:0.8rem">'
    'Ontology-Driven Soft Computing Framework for Diabetes Healthcare &nbsp;·&nbsp; '
    'owlready2 &nbsp;·&nbsp; scikit-fuzzy &nbsp;·&nbsp; scikit-learn'
    '</div>',
    unsafe_allow_html=True,
)
