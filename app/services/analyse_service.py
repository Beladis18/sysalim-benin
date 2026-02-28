"""
Moteur d'analyse et de prédiction.
Calcul du score de risque + modèle ML de prédiction des prix.
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import MinMaxScaler
from app.models.schemas import (
    StockData, PrixData, MeteoData,
    ScoreRisque, PredictionPrix, NiveauRisque
)
from app.core.config import settings


# ─────────────────────────────────────────────
# CALCUL DU SCORE DE RISQUE
# ─────────────────────────────────────────────

def calculer_score_risque(
    stock: StockData,
    prix: PrixData,
    meteo: MeteoData | None
) -> ScoreRisque:
    """
    Score de risque de 0 à 100 basé sur 3 facteurs pondérés :
    
    1. Niveau de stock     → poids 45%
    2. Variation des prix  → poids 35%
    3. Facteur météo       → poids 20%
    """

    # ── 1. SCORE STOCK (0→100, 100 = stock critique) ──────────────
    pct_stock = stock.quantite_kg / max(stock.capacite_max_kg, 1)
    
    if pct_stock <= 0.10:
        score_stock = 100
    elif pct_stock <= 0.20:
        score_stock = 80 + (0.20 - pct_stock) / 0.10 * 20
    elif pct_stock <= 0.35:
        score_stock = 55 + (0.35 - pct_stock) / 0.15 * 25
    elif pct_stock <= 0.50:
        score_stock = 30 + (0.50 - pct_stock) / 0.15 * 25
    else:
        score_stock = max(0, 30 * (1 - (pct_stock - 0.50) / 0.50))

    # ── 2. SCORE PRIX (0→100, 100 = forte hausse) ─────────────────
    # Variation mensuelle
    var_mensuelle = 0.0
    if prix.prix_mois_precedent > 0:
        var_mensuelle = (prix.prix_actuel - prix.prix_mois_precedent) / prix.prix_mois_precedent

    # Variation annuelle
    var_annuelle = 0.0
    if prix.prix_annee_precedente > 0:
        var_annuelle = (prix.prix_actuel - prix.prix_annee_precedente) / prix.prix_annee_precedente

    # Score basé sur variation mensuelle principalement
    if var_mensuelle >= 0.50:
        score_prix = 100
    elif var_mensuelle >= 0.30:
        score_prix = 75 + (var_mensuelle - 0.30) / 0.20 * 25
    elif var_mensuelle >= 0.15:
        score_prix = 50 + (var_mensuelle - 0.15) / 0.15 * 25
    elif var_mensuelle >= 0.05:
        score_prix = 25 + (var_mensuelle - 0.05) / 0.10 * 25
    elif var_mensuelle < -0.10:
        score_prix = 5  # baisse de prix = bonne nouvelle
    else:
        score_prix = max(0, var_mensuelle * 100)

    # Bonus si hausse annuelle aussi
    if var_annuelle > 0.20:
        score_prix = min(100, score_prix + 10)

    # ── 3. SCORE MÉTÉO (0→100, 100 = conditions très défavorables) ─
    score_meteo = 0.0
    if meteo:
        # Sécheresse (faibles précipitations)
        if meteo.precipitations < 20:
            score_meteo += 40
        elif meteo.precipitations < 50:
            score_meteo += 20
        elif meteo.precipitations > 200:
            # Inondations
            score_meteo += 35

        # Chaleur extrême
        if meteo.temperature > 38:
            score_meteo += 30
        elif meteo.temperature > 35:
            score_meteo += 15

        # Humidité extrême (risque de moisissures)
        if meteo.humidite > 90:
            score_meteo += 15
        
        score_meteo = min(100, score_meteo)

    # ── SCORE FINAL PONDÉRÉ ────────────────────────────────────────
    poids_stock = 0.45
    poids_prix  = 0.35
    poids_meteo = 0.20

    if meteo is None:
        # Sans météo : redistribuer les poids
        poids_stock = 0.55
        poids_prix  = 0.45
        poids_meteo = 0.0

    score_final = (
        score_stock * poids_stock +
        score_prix  * poids_prix  +
        score_meteo * poids_meteo
    )
    score_final = round(min(100, max(0, score_final)), 1)

    # ── NIVEAU DE RISQUE ──────────────────────────────────────────
    seuil_eleve = settings.SEUIL_RISQUE_ELEVE
    seuil_moyen = settings.SEUIL_RISQUE_MOYEN

    if score_final >= 85:
        niveau = NiveauRisque.CRITIQUE
    elif score_final >= seuil_eleve:
        niveau = NiveauRisque.ELEVE
    elif score_final >= seuil_moyen:
        niveau = NiveauRisque.MOYEN
    else:
        niveau = NiveauRisque.FAIBLE

    facteurs = {
        "score_stock": round(score_stock, 1),
        "score_prix":  round(score_prix, 1),
        "score_meteo": round(score_meteo, 1),
        "pct_stock":   round(pct_stock * 100, 1),
        "variation_prix_mensuelle_pct": round(var_mensuelle * 100, 1),
        "variation_prix_annuelle_pct":  round(var_annuelle * 100, 1),
    }

    return ScoreRisque(score=score_final, niveau=niveau, facteurs=facteurs)


# ─────────────────────────────────────────────
# PRÉDICTION DES PRIX (ML - Régression Linéaire)
# ─────────────────────────────────────────────

def predire_prix(prix: PrixData, meteo: MeteoData | None = None) -> PredictionPrix:
    """
    Modèle de régression linéaire pour prédire l'évolution des prix.
    
    Features utilisées :
    - Historique des prix (annuel, mensuel, actuel)
    - Score météo (si disponible)
    - Mois de l'année (saisonnalité)
    """
    import datetime

    # ── Construire série temporelle historique ─────────────────────
    # Points temporels : t-12mois, t-1mois, t-actuel (en jours depuis t-12mois)
    t = np.array([0, 335, 365]).reshape(-1, 1)
    y = np.array([
        prix.prix_annee_precedente,
        prix.prix_mois_precedent,
        prix.prix_actuel
    ])

    # ── Modèle de régression ───────────────────────────────────────
    model = LinearRegression()
    model.fit(t, y)

    # Prédictions à 30 et 60 jours
    t_30  = np.array([[395]])
    t_60  = np.array([[425]])

    prix_30j = float(model.predict(t_30)[0])
    prix_60j = float(model.predict(t_60)[0])

    # ── Ajustement saisonnier ──────────────────────────────────────
    mois = datetime.datetime.now().month
    # Pic de prix : mars-mai (saison sèche, faibles stocks)
    # Baisse : sept-nov (après récolte)
    facteur_saisonnier = {
        1: 1.05, 2: 1.08, 3: 1.12, 4: 1.10, 5: 1.05,
        6: 1.00, 7: 0.98, 8: 0.95, 9: 0.92, 10: 0.90,
        11: 0.95, 12: 1.02
    }
    mois_cible_30 = ((mois - 1 + 1) % 12) + 1  # mois dans 1 mois
    mois_cible_60 = ((mois - 1 + 2) % 12) + 1  # mois dans 2 mois

    prix_30j *= facteur_saisonnier.get(mois_cible_30, 1.0)
    prix_60j *= facteur_saisonnier.get(mois_cible_60, 1.0)

    # ── Ajustement météo ───────────────────────────────────────────
    if meteo:
        # Sécheresse → hausse future des prix
        if meteo.precipitations < 20 and meteo.temperature > 35:
            prix_30j *= 1.08
            prix_60j *= 1.15
        elif meteo.precipitations > 200:
            # Inondations → perturbation de l'offre
            prix_30j *= 1.05
            prix_60j *= 1.10

    # ── S'assurer que les prix restent positifs ────────────────────
    prix_30j = max(prix.prix_actuel * 0.5, prix_30j)
    prix_60j = max(prix.prix_actuel * 0.5, prix_60j)

    var_30j = ((prix_30j - prix.prix_actuel) / max(prix.prix_actuel, 1)) * 100
    var_60j = ((prix_60j - prix.prix_actuel) / max(prix.prix_actuel, 1)) * 100

    if var_30j > 5:
        tendance = "hausse"
    elif var_30j < -5:
        tendance = "baisse"
    else:
        tendance = "stable"

    return PredictionPrix(
        produit=prix.produit,
        zone=prix.zone,
        prix_actuel=round(prix.prix_actuel, 0),
        prix_predit_30j=round(prix_30j, 0),
        prix_predit_60j=round(prix_60j, 0),
        variation_pct_30j=round(var_30j, 1),
        variation_pct_60j=round(var_60j, 1),
        tendance=tendance
    )
