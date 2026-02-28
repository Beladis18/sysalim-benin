import os

class Settings:
    DATA_MODE: str = os.getenv("DATA_MODE", "mock")
    PROJET1_BASE_URL: str = os.getenv("PROJET1_BASE_URL", "http://localhost:8001")
    PROJET1_API_KEY: str = os.getenv("PROJET1_API_KEY", "")
    OPENWEATHER_API_KEY: str = os.getenv("OPENWEATHER_API_KEY", "your_openweather_api_key_here")
    OPENWEATHER_BASE_URL: str = os.getenv("OPENWEATHER_BASE_URL", "https://api.openweathermap.org/data/2.5")
    APP_HOST: str = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT: int = int(os.getenv("APP_PORT", "8002"))
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"
    SEUIL_RISQUE_ELEVE: int = int(os.getenv("SEUIL_RISQUE_ELEVE", "70"))
    SEUIL_RISQUE_MOYEN: int = int(os.getenv("SEUIL_RISQUE_MOYEN", "40"))

    def __init__(self):
        # Charger le .env si présent
        env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env")
        if os.path.exists(env_path):
            with open(env_path) as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, _, val = line.partition("=")
                        os.environ.setdefault(key.strip(), val.strip())
            # Recharger après env
            self.DATA_MODE = os.getenv("DATA_MODE", "mock")
            self.OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "your_openweather_api_key_here")
            self.SEUIL_RISQUE_ELEVE = int(os.getenv("SEUIL_RISQUE_ELEVE", "70"))
            self.SEUIL_RISQUE_MOYEN = int(os.getenv("SEUIL_RISQUE_MOYEN", "40"))

settings = Settings()