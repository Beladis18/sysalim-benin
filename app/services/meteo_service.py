"""
Service météorologique via OpenWeatherMap API.
Retourne les données météo pour les zones du Bénin.
"""

import random
from app.models.schemas import MeteoData
from app.core.config import settings

# Coordonnées GPS des villes principales du Bénin
COORDS_ZONES = {
    "Cotonou":       {"lat": 6.3703, "lon": 2.3912},
    "Parakou":       {"lat": 9.3372, "lon": 2.6285},
    "Abomey-Calavi": {"lat": 6.4494, "lon": 2.3557},
    "Djougou":       {"lat": 9.7085, "lon": 1.6660},
    "Bohicon":       {"lat": 7.1797, "lon": 2.0674},
    "Kandi":         {"lat": 11.1340, "lon": 2.9381},
    "Porto-Novo":    {"lat": 6.4965, "lon": 2.6289},
    "Natitingou":    {"lat": 10.3077, "lon": 1.3762},
    "Lokossa":       {"lat": 6.6375, "lon": 1.7158},
    "Savè":          {"lat": 8.0333, "lon": 2.4833},
}


def _get_mock_meteo(zone: str) -> MeteoData:
    """Météo simulée si pas de clé API OpenWeather."""
    import datetime
    mois = datetime.datetime.now().month
    saison_seche = mois in [11, 12, 1, 2, 3]

    if saison_seche:
        temp  = random.uniform(25, 38)
        hum   = random.uniform(20, 50)
        pluie = random.uniform(0, 10)
        desc  = random.choice(["Ciel dégagé", "Partiellement nuageux", "Nuageux"])
    else:
        temp  = random.uniform(22, 32)
        hum   = random.uniform(60, 95)
        pluie = random.uniform(20, 150)
        desc  = random.choice(["Averses légères", "Fortes pluies", "Nuageux"])

    return MeteoData(
        zone=zone,
        temperature=round(temp, 1),
        humidite=round(hum, 1),
        precipitations=round(pluie, 1),
        description=desc
    )


async def get_meteo(zone: str) -> MeteoData:
    """
    Récupère les données météo pour une zone.
    Utilise OpenWeather si clé disponible, sinon mock.
    """
    api_key = settings.OPENWEATHER_API_KEY

    if not api_key or api_key == "your_openweather_api_key_here":
        return _get_mock_meteo(zone)

    # Normaliser le nom de zone
    zone_norm = zone.strip().title()
    coords = None
    for z, c in COORDS_ZONES.items():
        if z.lower() in zone_norm.lower() or zone_norm.lower() in z.lower():
            coords = c
            zone_norm = z
            break

    if not coords:
        coords = COORDS_ZONES["Cotonou"]

    try:
        import httpx
        async with httpx.AsyncClient(timeout=8.0) as client:
            url = (
                f"{settings.OPENWEATHER_BASE_URL}/weather"
                f"?lat={coords['lat']}&lon={coords['lon']}"
                f"&appid={api_key}&units=metric&lang=fr"
            )
            resp = await client.get(url)
            resp.raise_for_status()
            data = resp.json()

            pluie = data.get("rain", {}).get("1h", 0) * 24 * 30
            if pluie == 0:
                pluie = max(0, (data["main"]["humidity"] - 40) * 1.5)

            return MeteoData(
                zone=zone_norm,
                temperature=round(data["main"]["temp"], 1),
                humidite=round(data["main"]["humidity"], 1),
                precipitations=round(pluie, 1),
                description=data["weather"][0]["description"].capitalize()
            )

    except Exception as e:
        print(f"⚠️  OpenWeather erreur pour {zone}: {e} → fallback mock")
        return _get_mock_meteo(zone)