"""
Point d'entrée — Projet 2 : Système d'Alerte Précoce de Risque de Pénurie
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.core.config import settings

app = FastAPI(
    title="🌾 Système d'Alerte Précoce — Bénin",
    description="""
## Projet 2 : Analyse prédictive des risques alimentaires au Bénin

Ce service analyse les données de stocks, de prix et de météo pour :
- **Calculer un score de risque** de pénurie (0 → 100)
- **Prédire l'évolution des prix** à 30 et 60 jours
- **Générer des alertes** et recommandations d'action

### Sources de données
- **Stocks & Prix** : Projet 1 (mode mock en développement)
- **Météo** : OpenWeatherMap API

### Comment tester
Essayez : `GET /alert/mais/Parakou` ou `GET /dashboard/Cotonou`
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS — permet à l'interface Python/web de communiquer avec l'API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")


@app.get("/", tags=["Statut"])
async def root():
    return {
        "service": "Système d'Alerte Précoce — Bénin",
        "version": "1.0.0",
        "status": "✅ Opérationnel",
        "mode_donnees": settings.DATA_MODE,
        "docs": "/docs",
        "endpoints_principaux": {
            "alerte": "/api/v1/alert/{produit}/{region}",
            "analyse_complete": "/api/v1/analyse/{produit}/{region}",
            "prediction": "/api/v1/prediction/{produit}/{region}",
            "dashboard_zone": "/api/v1/dashboard/{region}",
            "score_risque": "/api/v1/score/{produit}/{region}",
        }
    }


@app.get("/health", tags=["Statut"])
async def health_check():
    return {"status": "ok", "mode": settings.DATA_MODE}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=settings.DEBUG
    )
