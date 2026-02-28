from typing import Optional
from enum import Enum
from dataclasses import dataclass, field


class NiveauRisque(str, Enum):
    FAIBLE   = "Faible"
    MOYEN    = "Moyen"
    ELEVE    = "Élevé"
    CRITIQUE = "Critique"

class NiveauStock(str, Enum):
    ABONDANT = "Abondant"
    NORMAL   = "Normal"
    FAIBLE   = "Faible"
    CRITIQUE = "Critique"

@dataclass
class StockData:
    produit: str
    zone: str
    quantite_kg: float
    capacite_max_kg: float
    date_maj: str

@dataclass
class PrixData:
    produit: str
    marche: str
    zone: str
    prix_actuel: float
    prix_mois_precedent: float
    prix_annee_precedente: float

@dataclass
class MeteoData:
    zone: str
    temperature: float
    humidite: float
    precipitations: float
    description: str

@dataclass
class ScoreRisque:
    score: float
    niveau: NiveauRisque
    facteurs: dict

@dataclass
class PredictionPrix:
    produit: str
    zone: str
    prix_actuel: float
    prix_predit_30j: float
    prix_predit_60j: float
    variation_pct_30j: float
    variation_pct_60j: float
    tendance: str

@dataclass
class AlerteResponse:
    produit: str
    region: str
    stock_level: NiveauStock
    stock_pct: float
    risk_score: float
    niveau_risque: NiveauRisque
    alert: str
    recommandations: list = field(default_factory=list)
    meteo: Optional[MeteoData] = None
    prediction_prix: Optional[PredictionPrix] = None

@dataclass
class AnalyseCompleteResponse:
    produit: str
    region: str
    stock: StockData
    prix: PrixData
    meteo: Optional[MeteoData]
    score_risque: ScoreRisque
    prediction_prix: PredictionPrix
    alerte: AlerteResponse