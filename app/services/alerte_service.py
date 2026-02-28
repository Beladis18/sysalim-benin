"""
Service de génération des alertes et recommandations.
"""

from app.models.schemas import (
    StockData, PrixData, MeteoData,
    ScoreRisque, PredictionPrix, AlerteResponse,
    NiveauRisque, NiveauStock
)

def determiner_niveau_stock(quantite_kg: float, capacite_max_kg: float) -> tuple[NiveauStock, float]:
    pct = (quantite_kg / max(capacite_max_kg, 1)) * 100
    if pct >= 70:
        return NiveauStock.ABONDANT, pct
    elif pct >= 40:
        return NiveauStock.NORMAL, pct
    elif pct >= 20:
        return NiveauStock.FAIBLE, pct
    else:
        return NiveauStock.CRITIQUE, pct


def generer_message_alerte(
    produit: str,
    zone: str,
    score: ScoreRisque,
    prediction: PredictionPrix,
    niveau_stock: NiveauStock
) -> str:
    produit_cap = produit.capitalize()

    if score.niveau == NiveauRisque.CRITIQUE:
        return (
            f"🚨 ALERTE CRITIQUE : Pénurie imminente de {produit_cap} à {zone}. "
            f"Stock en état critique et prix en forte hausse. Action immédiate requise."
        )
    elif score.niveau == NiveauRisque.ELEVE:
        semaines = 2 if score.score >= 80 else 3
        return (
            f"⚠️ Risque élevé de pénurie de {produit_cap} à {zone} "
            f"dans environ {semaines} semaines. Approvisionnement urgent recommandé."
        )
    elif score.niveau == NiveauRisque.MOYEN:
        return (
            f"⚡ Situation à surveiller pour {produit_cap} à {zone}. "
            f"Les prix montrent une tendance à la {prediction.tendance} "
            f"et les stocks nécessitent un suivi régulier."
        )
    else:
        return (
            f"✅ Situation stable pour {produit_cap} à {zone}. "
            f"Stocks satisfaisants et prix sous contrôle."
        )


def generer_recommandations(
    score: ScoreRisque,
    niveau_stock: NiveauStock,
    prediction: PredictionPrix,
    meteo: MeteoData | None
) -> list[str]:
    recs = []

    # Recommandations stock
    if niveau_stock in [NiveauStock.CRITIQUE, NiveauStock.FAIBLE]:
        recs.append("📦 Déclencher un approvisionnement d'urgence auprès des zones excédentaires")
        recs.append("🏪 Contacter les fournisseurs régionaux pour un réapprovisionnement rapide")

    # Recommandations prix
    if prediction.tendance == "hausse" and prediction.variation_pct_30j > 10:
        recs.append(f"💰 Anticiper une hausse des prix de ~{prediction.variation_pct_30j:.0f}% d'ici 30 jours — envisager des achats préventifs")
        recs.append("📊 Informer les comités de marché locaux de la tendance inflationniste")

    # Recommandations météo
    if meteo:
        if meteo.precipitations < 20:
            recs.append("🌵 Sécheresse détectée — surveiller l'impact sur les cultures en cours")
        if meteo.precipitations > 200:
            recs.append("🌧️ Risque d'inondation — vérifier les voies d'accès aux marchés et zones de stockage")
        if meteo.temperature > 37:
            recs.append("🌡️ Température élevée — renforcer les conditions de conservation des stocks")

    # Recommandations générales selon niveau
    if score.niveau == NiveauRisque.CRITIQUE:
        recs.append("🏛️ Alerter les autorités locales et le ministère de l'Agriculture")
        recs.append("🔄 Activer les réserves stratégiques nationales si disponibles")
    elif score.niveau == NiveauRisque.ELEVE:
        recs.append("📡 Renforcer la fréquence de collecte des données de marché")

    if not recs:
        recs.append("✅ Maintenir la surveillance habituelle — aucune action urgente requise")

    return recs


def generer_alerte_complete(
    stock: StockData,
    prix: PrixData,
    meteo: MeteoData | None,
    score: ScoreRisque,
    prediction: PredictionPrix
) -> AlerteResponse:

    niveau_stock, pct_stock = determiner_niveau_stock(stock.quantite_kg, stock.capacite_max_kg)
    message = generer_message_alerte(stock.produit, stock.zone, score, prediction, niveau_stock)
    recommandations = generer_recommandations(score, niveau_stock, prediction, meteo)

    return AlerteResponse(
        produit=stock.produit,
        region=stock.zone,
        stock_level=niveau_stock,
        stock_pct=round(pct_stock, 1),
        risk_score=score.score,
        niveau_risque=score.niveau,
        alert=message,
        recommandations=recommandations,
        meteo=meteo,
        prediction_prix=prediction
    )