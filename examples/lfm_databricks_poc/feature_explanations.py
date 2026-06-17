"""
Mapping des features ML → explications métier pour le composant "Pourquoi ce risque ?".

Chaque feature du modèle de prédiction de rachat est associée à :
- un label lisible
- une explication du sens de la feature
- une fonction qui génère une explication contextuelle selon la valeur du contrat
"""

from dataclasses import dataclass
from typing import Callable


@dataclass
class FeatureExplanation:
    label: str
    description: str
    icon: str
    get_context: Callable[[float | None], str] | None = None


def _fmt_eur(v: float) -> str:
    return f"{v:,.0f} €".replace(",", " ")


def _fmt_days(v: float) -> str:
    years = int(v // 365)
    months = int((v % 365) // 30)
    if years >= 1:
        return f"{years} an{'s' if years > 1 else ''} et {months} mois"
    return f"{int(v // 30)} mois"


def _encours_context(v: float | None) -> str:
    if v is None:
        return "L'encours est un indicateur clé : plus il est élevé, plus le rachat représente un enjeu financier important pour l'épargnant."
    if v > 100_000:
        return f"L'encours de {_fmt_eur(v)} est significatif. Les contrats à fort encours présentent un risque de rachat élevé car la somme disponible est attractive."
    if v > 30_000:
        return f"Avec {_fmt_eur(v)} d'encours, le contrat dispose d'une valeur de rachat notable qui peut inciter à une sortie."
    return f"L'encours de {_fmt_eur(v)} reste modeste, mais contribue au profil de risque global du contrat."


def _anciennete_jours_context(v: float | None) -> str:
    if v is None:
        return "L'ancienneté du contrat influence fortement le risque : les contrats récents (< 3 ans) et les contrats très anciens (> 8 ans) sont les plus susceptibles d'être rachetés."
    label = _fmt_days(v)
    years = v / 365
    if years < 3:
        return f"Avec seulement {label} d'ancienneté, le contrat est encore jeune. Les épargnants rachètent souvent tôt s'ils ont un besoin urgent de liquidité ou s'ils sont insatisfaits du produit."
    if years < 8:
        return f"L'ancienneté de {label} place le contrat dans une zone de stabilité relative, mais la fiscalité avantageuse acquise après 8 ans n'est pas encore atteinte."
    return f"À {label}, le contrat a franchi le seuil fiscal des 8 ans. Les rachats partiels ou totaux deviennent plus attractifs fiscalement, ce qui augmente le risque."


def _anciennete_annees_context(v: float | None) -> str:
    if v is None:
        return "L'ancienneté en années est une vue complémentaire qui capture les effets fiscaux et comportementaux à long terme."
    if v < 3:
        return f"À {v:.1f} an(s), le contrat est récent. Risque lié à un changement de situation de l'épargnant ou à une insatisfaction produit."
    if v < 8:
        return f"À {v:.1f} ans, le contrat n'a pas encore atteint l'avantage fiscal des 8 ans. C'est une période charnière pour le risque de rachat."
    return f"À {v:.1f} ans, l'épargnant bénéficie de l'avantage fiscal. Le risque de rachat partiel augmente car le coût fiscal est réduit."


def _taux_rendement_context(v: float | None) -> str:
    if v is None:
        return "Un taux de rendement faible par rapport aux alternatives du marché pousse les épargnants à arbitrer vers d'autres placements."
    if v < 1.5:
        return f"Le taux de {v:.2f}% est faible. Face aux taux actuels du marché, l'épargnant a une incitation forte à racheter pour réinvestir ailleurs."
    if v < 3.0:
        return f"Le taux de {v:.2f}% reste en dessous des alternatives actuelles (livrets, obligations). Risque d'arbitrage modéré."
    return f"Le taux de {v:.2f}% est compétitif. Un bon rendement réduit le risque de rachat par insatisfaction."


def _age_souscripteur_context(v: float | None) -> str:
    if v is None:
        return "L'âge du souscripteur détermine ses besoins de liquidité et son horizon de placement."
    if v < 40:
        return f"À {int(v)} ans, l'épargnant a un long horizon. Les rachats sont souvent liés à des projets (immobilier, études) plutôt qu'à des besoins immédiats."
    if v < 60:
        return f"À {int(v)} ans, l'épargnant peut anticiper la retraite. Le risque de rachat augmente pour sécuriser ou diversifier l'épargne."
    return f"À {int(v)} ans, l'épargnant approche ou est à la retraite. Les rachats pour compléter les revenus sont fréquents."


def _nb_versements_context(v: float | None) -> str:
    if v is None:
        return "La régularité des versements reflète l'engagement de l'épargnant. Un arrêt des versements précède souvent un rachat."
    if v < 3:
        return f"Avec {int(v)} versement(s), l'épargnant est peu engagé. Le faible nombre de versements est un signal de risque de rachat élevé."
    if v < 12:
        return f"Avec {int(v)} versements, l'engagement est modéré. Un suivi de la relation client est recommandé."
    return f"Avec {int(v)} versements, l'épargnant montre un engagement régulier. Cela réduit le risque de rachat spontané."


FEATURE_CATALOG: dict[str, FeatureExplanation] = {
    "encours_actuel_eur": FeatureExplanation(
        label="Encours actuel du contrat",
        description="Valeur actuelle du contrat en euros. Plus l'encours est élevé, plus la tentation de rachat est forte.",
        icon="💰",
        get_context=_encours_context,
    ),
    "anciennete_contrat_jours": FeatureExplanation(
        label="Ancienneté du contrat",
        description="Nombre de jours depuis la souscription. Détermine le stade fiscal et comportemental du contrat.",
        icon="📅",
        get_context=_anciennete_jours_context,
    ),
    "anciennete_annees": FeatureExplanation(
        label="Ancienneté en années",
        description="Vision annuelle de l'ancienneté, capturant les seuils fiscaux clés (notamment les 8 ans).",
        icon="🗓️",
        get_context=_anciennete_annees_context,
    ),
    "taux_rendement": FeatureExplanation(
        label="Taux de rendement",
        description="Taux servi sur le fonds en euros. Un faible rendement par rapport au marché pousse au rachat.",
        icon="📈",
        get_context=_taux_rendement_context,
    ),
    "age_souscripteur": FeatureExplanation(
        label="Âge du souscripteur",
        description="L'âge influence l'horizon de placement et les besoins de liquidité de l'épargnant.",
        icon="👤",
        get_context=_age_souscripteur_context,
    ),
    "nb_versements": FeatureExplanation(
        label="Nombre de versements",
        description="Fréquence des versements. Un arrêt des versements est souvent précurseur d'un rachat.",
        icon="🔄",
        get_context=_nb_versements_context,
    ),
}


def get_explanation(feature_name: str) -> FeatureExplanation | None:
    """Retourne l'explication d'une feature, ou None si inconnue."""
    return FEATURE_CATALOG.get(feature_name)


def get_feature_label(feature_name: str) -> str:
    """Retourne le label lisible d'une feature, ou le nom brut si inconnue."""
    exp = FEATURE_CATALOG.get(feature_name)
    return exp.label if exp else feature_name.replace("_", " ").title()
