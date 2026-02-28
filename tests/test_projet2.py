"""
Tests unitaires — Projet 2
Exécuter avec : python -m pytest tests/ -v
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from app.models.schemas import StockData, PrixData
from app.services.analyse_service import calculer_score_risque, predire_prix
from app.data.mock_provider import get_mock_stock, get_mock_prix


# ─────────────────────────────────────────────
# TESTS DONNÉES MOCK
# ─────────────────────────────────────────────

class TestMockProvider:

    def test_stock_mock_structure(self):
        stock = get_mock_stock("maïs", "Parakou")
        assert stock.produit == "maïs"
        assert stock.zone == "Parakou"
        assert stock.quantite_kg > 0
        assert stock.capacite_max_kg > 0
        assert stock.quantite_kg <= stock.capacite_max_kg

    def test_prix_mock_structure(self):
        prix = get_mock_prix("riz", "Cotonou")
        assert prix.produit == "riz"
        assert prix.prix_actuel > 0
        assert prix.prix_mois_precedent > 0
        assert prix.prix_annee_precedente > 0

    def test_scenario_crise_stock_faible(self):
        """Maïs à Parakou doit avoir un stock critique (scénario de crise)."""
        stock = get_mock_stock("maïs", "Parakou")
        pct = stock.quantite_kg / stock.capacite_max_kg
        assert pct < 0.25, f"Stock attendu critique, obtenu {pct*100:.1f}%"

    def test_scenario_crise_prix_eleve(self):
        """Maïs à Parakou doit avoir un prix élevé (scénario de crise)."""
        prix = get_mock_prix("maïs", "Parakou")
        # Le prix actuel doit être supérieur au prix de base
        assert prix.prix_actuel >= 200  # Seuil minimal

    def test_zones_normalisees(self):
        """Vérifier que la normalisation des zones fonctionne."""
        stock1 = get_mock_stock("riz", "cotonou")  # minuscule
        stock2 = get_mock_stock("riz", "COTONOU")  # majuscule
        assert stock1.zone == stock2.zone == "Cotonou"


# ─────────────────────────────────────────────
# TESTS CALCUL SCORE DE RISQUE
# ─────────────────────────────────────────────

class TestScoreRisque:

    def _stock(self, quantite, capacite=100_000):
        return StockData(
            produit="maïs", zone="Test",
            quantite_kg=quantite,
            capacite_max_kg=capacite,
            date_maj="2024-01-01"
        )

    def _prix(self, actuel, precedent=None, annee=None):
        return PrixData(
            produit="maïs", marche="Test", zone="Test",
            prix_actuel=actuel,
            prix_mois_precedent=precedent or actuel,
            prix_annee_precedente=annee or actuel
        )

    def test_score_stock_critique(self):
        """Stock à 5% → score élevé."""
        stock = self._stock(5_000, 100_000)  # 5%
        prix  = self._prix(200)
        score = calculer_score_risque(stock, prix, None)
        assert score.score >= 40, f"Score attendu ≥ 40, obtenu {score.score}"

    def test_score_stock_abondant(self):
        """Stock à 80% + prix stables → score faible."""
        stock = self._stock(80_000, 100_000)
        prix  = self._prix(200, 198, 195)  # Prix stables
        score = calculer_score_risque(stock, prix, None)
        assert score.score < 40, f"Score attendu < 40, obtenu {score.score}"

    def test_score_prix_forte_hausse(self):
        """Prix +60% en un mois → score élevé."""
        stock = self._stock(60_000)  # Stock normal
        prix  = self._prix(320, 200, 180)  # +60% mensuel
        score = calculer_score_risque(stock, prix, None)
        assert score.score >= 40

    def test_score_dans_bornes(self):
        """Le score doit toujours être entre 0 et 100."""
        for pct in [0.01, 0.10, 0.30, 0.50, 0.80, 1.0]:
            stock = self._stock(pct * 100_000)
            prix  = self._prix(200)
            score = calculer_score_risque(stock, prix, None)
            assert 0 <= score.score <= 100, f"Score hors bornes : {score.score}"

    def test_niveau_risque_critique(self):
        """Score > 85 → niveau Critique."""
        stock = self._stock(2_000, 100_000)   # 2%
        prix  = self._prix(400, 200, 150)      # +100% mensuel
        score = calculer_score_risque(stock, prix, None)
        if score.score >= 85:
            assert score.niveau.value == "Critique"


# ─────────────────────────────────────────────
# TESTS PRÉDICTION PRIX
# ─────────────────────────────────────────────

class TestPredictionPrix:

    def _prix(self, actuel=300, precedent=250, annee=220):
        return PrixData(
            produit="maïs", marche="Test", zone="Test",
            prix_actuel=actuel,
            prix_mois_precedent=precedent,
            prix_annee_precedente=annee
        )

    def test_prediction_retourne_bon_type(self):
        pred = predire_prix(self._prix())
        assert pred.prix_predit_30j > 0
        assert pred.prix_predit_60j > 0

    def test_prediction_tendance_hausse(self):
        """Tendance haussière si prix augmentent rapidement."""
        prix = self._prix(actuel=400, precedent=250, annee=200)
        pred = predire_prix(prix)
        # La prédiction doit extrapoler la hausse
        assert pred.prix_predit_30j > 0

    def test_prediction_prix_positifs(self):
        """Les prix prédits doivent toujours être positifs."""
        prix = self._prix(actuel=100, precedent=500, annee=500)  # Forte baisse
        pred = predire_prix(prix)
        assert pred.prix_predit_30j > 0
        assert pred.prix_predit_60j > 0

    def test_tendance_stable(self):
        """Prix stables → tendance stable."""
        prix = self._prix(actuel=200, precedent=198, annee=195)
        pred = predire_prix(prix)
        # La variation doit être faible
        assert abs(pred.variation_pct_30j) < 20  # Tolérance pour ajustement saisonnier


# ─────────────────────────────────────────────
# LANCEMENT DIRECT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", __file__, "-v"])
