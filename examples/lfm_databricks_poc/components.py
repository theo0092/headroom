"""
Composants Streamlit pour le POC LFM Databricks.
Fournit le composant "Pourquoi ce risque ?" avec explications métier enrichies.
"""

import streamlit as st

from .feature_explanations import get_explanation, get_feature_label


def render_pourquoi_ce_risque(
    top_features: list[tuple[str, float]],
    contract_values: dict[str, float] | None = None,
    max_features: int = 3,
) -> None:
    """
    Affiche la section "Pourquoi ce risque ?" avec des explications lisibles.

    Args:
        top_features: Liste de (feature_name, importance_score) triée par importance décroissante.
        contract_values: Valeurs réelles du contrat pour les features (optionnel, enrichit les explications).
        max_features: Nombre maximum de features à afficher (défaut: 3).
    """
    st.markdown("### 🧠 Pourquoi ce risque ?")
    st.caption(
        "Facteurs qui expliquent le risque de rachat de ce contrat, "
        "selon le modèle de prédiction."
    )

    features_to_show = top_features[:max_features]

    for rank, (feature_name, importance) in enumerate(features_to_show, start=1):
        explanation = get_explanation(feature_name)
        label = explanation.label if explanation else get_feature_label(feature_name)
        icon = explanation.icon if explanation else "📊"

        contract_value = (contract_values or {}).get(feature_name)

        with st.container():
            col_rank, col_content = st.columns([1, 11])

            with col_rank:
                st.markdown(
                    f"<div style='font-size:1.8rem;font-weight:700;color:#FF6B35;line-height:1.2'>{rank}</div>",
                    unsafe_allow_html=True,
                )

            with col_content:
                st.markdown(f"**{icon} {label}**")

                if explanation:
                    if explanation.get_context and contract_value is not None:
                        context_text = explanation.get_context(contract_value)
                    elif explanation.get_context:
                        context_text = explanation.get_context(None)
                    else:
                        context_text = explanation.description
                    st.markdown(f"_{context_text}_")
                else:
                    st.caption(f"Feature technique : `{feature_name}`")

                _render_importance_bar(importance)

            st.divider()


def _render_importance_bar(importance: float) -> None:
    """Affiche une barre visuelle de l'importance relative (0-1)."""
    pct = min(max(importance * 100, 0), 100)
    bar_color = "#FF6B35" if pct > 60 else "#FFA500" if pct > 30 else "#4CAF50"
    st.markdown(
        f"""
        <div style="margin-top:4px;">
          <div style="display:flex;align-items:center;gap:8px;">
            <div style="flex:1;background:#2a2a2a;border-radius:4px;height:6px;">
              <div style="width:{pct:.1f}%;background:{bar_color};height:6px;border-radius:4px;"></div>
            </div>
            <span style="font-size:0.75rem;color:#888;min-width:40px">Impact {pct:.0f}%</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_risk_summary(
    score: float,
    top_features: list[tuple[str, float]],
    contract_values: dict[str, float] | None = None,
) -> None:
    """
    Affiche le score de risque + explication complète en une seule vue.

    Args:
        score: Score de probabilité de rachat (0-1).
        top_features: Features classées par importance décroissante.
        contract_values: Valeurs réelles du contrat pour contextualiser les explications.
    """
    risk_pct = score * 100
    if risk_pct >= 70:
        risk_label, risk_color, risk_emoji = "Risque élevé", "#FF4444", "🔴"
    elif risk_pct >= 40:
        risk_label, risk_color, risk_emoji = "Risque modéré", "#FFA500", "🟠"
    else:
        risk_label, risk_color, risk_emoji = "Risque faible", "#4CAF50", "🟢"

    st.markdown(
        f"""
        <div style="background:#1a1a1a;border-left:4px solid {risk_color};
                    padding:16px 20px;border-radius:8px;margin-bottom:24px;">
          <div style="font-size:0.85rem;color:#888;margin-bottom:4px;">Score de risque de rachat</div>
          <div style="font-size:2rem;font-weight:700;color:{risk_color}">
            {risk_emoji} {risk_pct:.0f}%
          </div>
          <div style="color:{risk_color};font-size:0.9rem;margin-top:4px">{risk_label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_pourquoi_ce_risque(top_features, contract_values)
