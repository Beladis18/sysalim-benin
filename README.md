# 🌾 SYSALIM — Système d'Alerte Précoce de Pénurie Alimentaire
## Projet 2 — Cours Python | Bénin

---

## 📁 Structure du Projet

```
projet2/
│
├── app/
│   ├── api/
│   │   └── routes.py           # Endpoints FastAPI
│   ├── core/
│   │   └── config.py           # Configuration (.env)
│   ├── data/
│   │   ├── mock_provider.py    # ✅ Données simulées (mode développement)
│   │   ├── api_provider.py     # 🔌 Connexion au Projet 1 (mode production)
│   │   └── data_router.py      # Sélecteur auto mock/api
│   ├── models/
│   │   └── schemas.py          # Modèles Pydantic
│   ├── services/
│   │   ├── analyse_service.py  # Score de risque + ML prédiction prix
│   │   ├── alerte_service.py   # Génération des alertes
│   │   └── meteo_service.py    # Intégration OpenWeatherMap
│   └── main.py                 # Application FastAPI
│
├── frontend/
│   └── interface.py            # Interface graphique Tkinter
│
├── tests/
│   └── test_projet2.py         # Tests unitaires
│
├── .env                        # Configuration (ne pas committer)
├── requirements.txt            # Dépendances
├── run.py                      # Script de lancement API
└── README.md
```

---

## 🚀 Installation et Lancement

### 1. Installer les dépendances
```bash
cd projet2
pip install -r requirements.txt
```

### 2. Configurer l'environnement
```bash
# Éditer le fichier .env
# Ajouter votre clé OpenWeatherMap si disponible
OPENWEATHER_API_KEY=votre_cle_ici
```

### 3. Lancer l'API FastAPI
```bash
python run.py
```

### 4. Lancer l'interface graphique (dans un autre terminal)
```bash
python frontend/interface.py
```

### 5. Consulter la documentation Swagger
```
http://localhost:8002/docs
```

---

## 🔌 Intégration avec le Projet 1

### Mode développement (actuel)
```env
DATA_MODE=mock
```
Les données sont simulées. Scénarios de crise prédéfinis pour Maïs/Parakou, Riz/Natitingou, etc.

### Mode production (quand vous avez les endpoints)
```env
DATA_MODE=api
PROJET1_BASE_URL=http://localhost:8001
PROJET1_API_KEY=votre_token_jwt
```

Puis adapter les URLs dans `app/data/api_provider.py` selon la structure réelle du Projet 1.

---

## 📡 Endpoints API

| Méthode | URL | Description |
|---------|-----|-------------|
| GET | `/api/v1/alert/{produit}/{region}` | Alerte rapide |
| GET | `/api/v1/analyse/{produit}/{region}` | Analyse complète |
| GET | `/api/v1/score/{produit}/{region}` | Score de risque seul |
| GET | `/api/v1/prediction/{produit}/{region}` | Prédiction des prix |
| GET | `/api/v1/dashboard/{region}` | Vue globale d'une zone |
| GET | `/api/v1/produits` | Liste des produits |
| GET | `/api/v1/zones` | Liste des zones |

### Exemple de réponse `/alert/mais/Parakou`
```json
{
  "produit": "maïs",
  "region": "Parakou",
  "stock_level": "Critique",
  "stock_pct": 12.3,
  "risk_score": 82.5,
  "niveau_risque": "Élevé",
  "alert": "⚠️ Risque élevé de pénurie de Maïs à Parakou dans environ 2 semaines.",
  "recommandations": ["📦 Déclencher un approvisionnement d'urgence..."],
  "prediction_prix": {
    "prix_actuel": 315,
    "prix_predit_30j": 380,
    "variation_pct_30j": 20.6,
    "tendance": "hausse"
  }
}
```

---

## 🧠 Modèle d'Analyse

### Score de Risque (0 → 100)
| Composante | Poids | Description |
|------------|-------|-------------|
| Stock      | 45%   | Pourcentage de remplissage des stocks |
| Prix       | 35%   | Variation mensuelle et annuelle |
| Météo      | 20%   | Sécheresse, inondations, chaleur |

### Niveaux d'Alerte
| Score | Niveau |
|-------|--------|
| 0-39  | ✅ Faible |
| 40-69 | ⚡ Moyen |
| 70-84 | ⚠️ Élevé |
| 85+   | 🚨 Critique |

### Prédiction des Prix
- Algorithme : Régression Linéaire (Scikit-learn)
- Horizon : 30 et 60 jours
- Features : historique des prix, saisonnalité, météo

---

## 🧪 Tests
```bash
python -m pytest tests/ -v
```

---

## 📦 Produits supportés
maïs, riz, mil, sorgho, haricot, igname, manioc, arachide, tomate, oignon

## 🗺️ Zones supportées
Cotonou, Parakou, Abomey-Calavi, Djougou, Bohicon, Kandi, Porto-Novo, Natitingou, Lokossa, Savè
