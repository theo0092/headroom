"""
POC LFM Databricks — App Streamlit de prédiction de rachat.

Point d'entrée : streamlit run examples/lfm_databricks_poc/app.py
"""

import streamlit as st

from .components import render_risk_summary

st.set_page_config(
    page_title="LFM — Risque de rachat",
    page_icon="🧠",
    layout="centered",
)

st.title("Analyse de risque de rachat")

# --- Données de démo (à remplacer par l'appel au modèle Databricks) ---
DEMO_CONTRACT = {
    "id": "CTR-2024-00142",
    "score": 0.78,
    "top_features": [
        ("encours_actuel_eur", 0.82),
        ("anciennete_contrat_jours", 0.61),
        ("anciennete_annees", 0.54),
    ],
    "values": {
        "encours_actuel_eur": 87_350.0,
        "anciennete_contrat_jours": 2_190.0,
        "anciennete_annees": 6.0,
    },
}

st.caption(f"Contrat : **{DEMO_CONTRACT['id']}**")

render_risk_summary(
    score=DEMO_CONTRACT["score"],
    top_features=DEMO_CONTRACT["top_features"],
    contract_values=DEMO_CONTRACT["values"],
)
