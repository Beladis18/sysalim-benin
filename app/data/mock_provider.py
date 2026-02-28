"""
Fournisseur de données MOCK.
Simule les réponses du Projet 1 tant que les endpoints réels ne sont pas disponibles.
Pour passer en mode réel : changer DATA_MODE=api dans .env
"""

import random
from datetime import datetime, timedelta
from app.models.schemas import StockData, PrixData

# ─────────────────────────────────────────────
# DONNÉES DE RÉFÉRENCE BÉNIN
# ─────────────────────────────────────────────

PRODUITS = [
    "maïs", "riz", "mil", "sorgho", "haricot",
    "igname", "manioc", "arachide", "tomate", "oignon"
]

ZONES = [
    "Cotonou", "Parakou", "Abomey-Calavi", "Djougou",
    "Bohicon", "Kandi", "Porto-Novo", "Natitingou",
    "Lokossa", "Savè"
]

# Prix de base réalistes en FCFA/kg
PRIX_BASE = {
    "maïs":    {"min": 150, "max": 350},
    "riz":     {"min": 400, "max": 700},
    "mil":     {"min": 200, "max": 400},
    "sorgho":  {"min": 180, "max": 380},
    "haricot": {"min": 500, "max": 900},
    "igname":  {"min": 200, "max": 500},
    "manioc":  {"min": 100, "max": 250},
    "arachide":{"min": 600, "max": 1000},
    "tomate":  {"min": 300, "max": 800},
    "oignon":  {"min": 350, "max": 700},
}

# Capacités de stock par zone (tonnes → kg)
CAPACITE_ZONES = {
    "Cotonou":        500_000,
    "Parakou":        400_000,
    "Abomey-Calavi":  350_000,
    "Djougou":        200_000,
    "Bohicon":        250_000,
    "Kandi":          180_000,
    "Porto-Novo":     300_000,
    "Natitingou":     150_000,
    "Lokossa":        180_000,
    "Savè":           160_000,
}

# ─────────────────────────────────────────────
# SCÉNARIOS DE CRISE SIMULÉS
# Pour tester les alertes sans attendre des vraies données
# ─────────────────────────────────────────────

SCENARIOS_CRISE = {
    ("maïs", "Parakou"):        {"stock_pct": 0.12, "hausse_prix": 1.45},
    ("riz", "Natitingou"):      {"stock_pct": 0.08, "hausse_prix": 1.60},
    ("haricot", "Kandi"):       {"stock_pct": 0.18, "hausse_prix": 1.35},
    ("tomate", "Cotonou"):      {"stock_pct": 0.25, "hausse_prix": 1.80},
    ("manioc", "Djougou"):      {"stock_pct": 0.15, "hausse_prix": 1.40},
}

def _normaliser_produit(produit: str) -> str:
    return produit.lower().strip()

def _normaliser_zone(zone: str) -> str:
    """Correspondance flexible sur les noms de zones."""
    zone = zone.strip().title()
    # Correspondances partielles
    for z in ZONES:
        if zone.lower() in z.lower() or z.lower() in zone.lower():
            return z
    return zone  # retourne tel quel si pas trouvé


def get_mock_stock(produit: str, zone: str) -> StockData:
    """Génère un stock simulé cohérent."""
    produit = _normaliser_produit(produit)
    zone    = _normaliser_zone(zone)

    capacite = CAPACITE_ZONES.get(zone, 200_000)
    cle_crise = (produit, zone)

    if cle_crise in SCENARIOS_CRISE:
        pct = SCENARIOS_CRISE[cle_crise]["stock_pct"]
        # Légère variation aléatoire autour du scénario
        pct += random.uniform(-0.03, 0.03)
    else:
        # Stock normal : entre 30% et 85%
        pct = random.uniform(0.30, 0.85)

    quantite = capacite * max(0.01, pct)
    date_maj = (datetime.now() - timedelta(hours=random.randint(1, 48))).strftime("%Y-%m-%d %H:%M")

    return StockData(
        produit=produit,
        zone=zone,
        quantite_kg=round(quantite, 2),
        capacite_max_kg=float(capacite),
        date_maj=date_maj
    )


def get_mock_prix(produit: str, zone: str) -> PrixData:
    """Génère des prix simulés avec historique cohérent."""
    produit = _normaliser_produit(produit)
    zone    = _normaliser_zone(zone)

    ref = PRIX_BASE.get(produit, {"min": 200, "max": 500})
    cle_crise = (produit, zone)

    prix_base = random.uniform(ref["min"], ref["max"])

    if cle_crise in SCENARIOS_CRISE:
        hausse = SCENARIOS_CRISE[cle_crise]["hausse_prix"]
        prix_actuel = round(prix_base * hausse, 0)
    else:
        variation = random.uniform(-0.10, 0.15)
        prix_actuel = round(prix_base * (1 + variation), 0)

    # Historique cohérent
    prix_mois_prec = round(prix_base * random.uniform(0.90, 1.10), 0)
    prix_annee_prec = round(prix_base * random.uniform(0.80, 1.05), 0)

    return PrixData(
        produit=produit,
        marche=f"Marché central de {zone}",
        zone=zone,
        prix_actuel=prix_actuel,
        prix_mois_precedent=prix_mois_prec,
        prix_annee_precedente=prix_annee_prec
    )


def get_all_produits() -> list[str]:
    return PRODUITS

def get_all_zones() -> list[str]:
    return ZONES

def get_all_stocks_zone(zone: str) -> list[StockData]:
    """Retourne les stocks de tous les produits pour une zone."""
    return [get_mock_stock(p, zone) for p in PRODUITS]

def get_all_prix_zone(zone: str) -> list[PrixData]:
    """Retourne les prix de tous les produits pour une zone."""
    return [get_mock_prix(p, zone) for p in PRODUITS]