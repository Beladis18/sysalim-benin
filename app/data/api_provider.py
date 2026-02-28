"""
Fournisseur de données RÉEL.
Consomme les endpoints du Projet 1 quand DATA_MODE=api
"""

import httpx
from app.models.schemas import StockData, PrixData
from app.core.config import settings


async def get_api_stock(produit: str, zone: str) -> StockData:
    """
    Appelle l'endpoint Projet 1 pour récupérer les stocks.
    
    À adapter selon les endpoints réels du Projet 1 :
    Exemple attendu : GET /stocks/{produit}/{zone}
    """
    headers = {}
    if settings.PROJET1_API_KEY:
        headers["Authorization"] = f"Bearer {settings.PROJET1_API_KEY}"

    async with httpx.AsyncClient(timeout=10.0) as client:
        # ⚠️ ADAPTER l'URL quand vous recevez les endpoints
        url = f"{settings.PROJET1_BASE_URL}/api/stocks/{produit}/{zone}"
        response = await client.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()

        # ⚠️ ADAPTER le mapping si la structure JSON diffère
        return StockData(
            produit=data.get("produit", produit),
            zone=data.get("zone", zone),
            quantite_kg=float(data.get("quantite_kg", data.get("quantite", 0))),
            capacite_max_kg=float(data.get("capacite_max_kg", data.get("capacite", 1))),
            date_maj=data.get("date_maj", data.get("updated_at", ""))
        )


async def get_api_prix(produit: str, zone: str) -> PrixData:
    """
    Appelle l'endpoint Projet 1 pour récupérer les prix.
    
    Exemple attendu : GET /prix/{produit}/{zone}
    """
    headers = {}
    if settings.PROJET1_API_KEY:
        headers["Authorization"] = f"Bearer {settings.PROJET1_API_KEY}"

    async with httpx.AsyncClient(timeout=10.0) as client:
        # ⚠️ ADAPTER l'URL quand vous recevez les endpoints
        url = f"{settings.PROJET1_BASE_URL}/api/prix/{produit}/{zone}"
        response = await client.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()

        return PrixData(
            produit=data.get("produit", produit),
            marche=data.get("marche", f"Marché de {zone}"),
            zone=data.get("zone", zone),
            prix_actuel=float(data.get("prix_actuel", 0)),
            prix_mois_precedent=float(data.get("prix_mois_precedent", data.get("prix_precedent", 0))),
            prix_annee_precedente=float(data.get("prix_annee_precedente", data.get("prix_base", 0)))
        )