"""
Endpoints FastAPI — Projet 2 : Système d'Alerte Précoce
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from app.data.data_router import get_stock, get_prix, get_produits, get_zones
from app.services.meteo_service import get_meteo
from app.services.analyse_service import calculer_score_risque, predire_prix
from app.services.alerte_service import generer_alerte_complete

router = APIRouter()


@router.get("/alert/{produit}/{region}", summary="Alerte rapide", tags=["Alertes"])
async def get_alerte(produit: str, region: str, inclure_meteo: bool = Query(True)):
    try:
        stock = await get_stock(produit, region)
        prix  = await get_prix(produit, region)
        meteo = await get_meteo(region) if inclure_meteo else None

        score      = calculer_score_risque(stock, prix, meteo)
        prediction = predire_prix(prix, meteo)
        alerte     = generer_alerte_complete(stock, prix, meteo, score, prediction)

        return {
            "produit":       alerte.produit,
            "region":        alerte.region,
            "stock_level":   alerte.stock_level.value,
            "stock_pct":     alerte.stock_pct,
            "risk_score":    alerte.risk_score,
            "niveau_risque": alerte.niveau_risque.value,
            "alert":         alerte.alert,
            "recommandations": alerte.recommandations,
            "meteo": {
                "temperature":   meteo.temperature,
                "humidite":      meteo.humidite,
                "precipitations":meteo.precipitations,
                "description":   meteo.description,
            } if meteo else None,
            "prediction_prix": {
                "prix_actuel":       prediction.prix_actuel,
                "prix_predit_30j":   prediction.prix_predit_30j,
                "prix_predit_60j":   prediction.prix_predit_60j,
                "variation_pct_30j": prediction.variation_pct_30j,
                "variation_pct_60j": prediction.variation_pct_60j,
                "tendance":          prediction.tendance,
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analyse/{produit}/{region}", summary="Analyse complète", tags=["Analyse"])
async def get_analyse_complete(produit: str, region: str):
    try:
        stock = await get_stock(produit, region)
        prix  = await get_prix(produit, region)
        meteo = await get_meteo(region)

        score      = calculer_score_risque(stock, prix, meteo)
        prediction = predire_prix(prix, meteo)
        alerte     = generer_alerte_complete(stock, prix, meteo, score, prediction)

        return {
            "produit": stock.produit,
            "region":  stock.zone,
            "stock": {
                "quantite_kg":    stock.quantite_kg,
                "capacite_max_kg":stock.capacite_max_kg,
                "date_maj":       stock.date_maj,
            },
            "prix": {
                "marche":               prix.marche,
                "prix_actuel":          prix.prix_actuel,
                "prix_mois_precedent":  prix.prix_mois_precedent,
                "prix_annee_precedente":prix.prix_annee_precedente,
            },
            "meteo": {
                "temperature":    meteo.temperature,
                "humidite":       meteo.humidite,
                "precipitations": meteo.precipitations,
                "description":    meteo.description,
            } if meteo else None,
            "score_risque": {
                "score":    score.score,
                "niveau":   score.niveau.value,
                "facteurs": score.facteurs,
            },
            "prediction_prix": {
                "prix_actuel":       prediction.prix_actuel,
                "prix_predit_30j":   prediction.prix_predit_30j,
                "prix_predit_60j":   prediction.prix_predit_60j,
                "variation_pct_30j": prediction.variation_pct_30j,
                "variation_pct_60j": prediction.variation_pct_60j,
                "tendance":          prediction.tendance,
            },
            "alerte": {
                "stock_level":     alerte.stock_level.value,
                "risk_score":      alerte.risk_score,
                "niveau_risque":   alerte.niveau_risque.value,
                "alert":           alerte.alert,
                "recommandations": alerte.recommandations,
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/score/{produit}/{region}", summary="Score de risque", tags=["Analyse"])
async def get_score_risque(produit: str, region: str):
    stock = await get_stock(produit, region)
    prix  = await get_prix(produit, region)
    meteo = await get_meteo(region)
    score = calculer_score_risque(stock, prix, meteo)
    return {"score": score.score, "niveau": score.niveau.value, "facteurs": score.facteurs}


@router.get("/prediction/{produit}/{region}", summary="Prédiction des prix", tags=["Prédiction"])
async def get_prediction_prix(produit: str, region: str):
    prix  = await get_prix(produit, region)
    meteo = await get_meteo(region)
    pred  = predire_prix(prix, meteo)
    return {
        "produit":           pred.produit,
        "zone":              pred.zone,
        "prix_actuel":       pred.prix_actuel,
        "prix_predit_30j":   pred.prix_predit_30j,
        "prix_predit_60j":   pred.prix_predit_60j,
        "variation_pct_30j": pred.variation_pct_30j,
        "variation_pct_60j": pred.variation_pct_60j,
        "tendance":          pred.tendance,
    }


@router.get("/dashboard/{region}", summary="Vue globale d'une région", tags=["Tableau de bord"])
async def get_dashboard_region(region: str):
    produits  = await get_produits()
    resultats = []

    for produit in produits:
        try:
            stock = await get_stock(produit, region)
            prix  = await get_prix(produit, region)
            meteo = await get_meteo(region)
            score = calculer_score_risque(stock, prix, meteo)
            resultats.append({
                "produit":      produit,
                "score_risque": score.score,
                "niveau_risque":score.niveau.value,
                "pct_stock":    round((stock.quantite_kg / stock.capacite_max_kg) * 100, 1),
                "prix_actuel":  prix.prix_actuel,
            })
        except Exception:
            continue

    resultats.sort(key=lambda x: x["score_risque"], reverse=True)

    return {
        "region":                region,
        "nb_produits_analyses":  len(resultats),
        "produits_critiques":    [r for r in resultats if r["score_risque"] >= 85],
        "produits_risque_eleve": [r for r in resultats if 70 <= r["score_risque"] < 85],
        "tous_produits":         resultats,
    }


@router.get("/produits", tags=["Référentiels"])
async def liste_produits():
    return {"produits": await get_produits()}

@router.get("/zones", tags=["Référentiels"])
async def liste_zones():
    return {"zones": await get_zones()}