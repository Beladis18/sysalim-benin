"""
Routeur de données.
Sélectionne automatiquement mock ou API réelle selon DATA_MODE dans .env
"""

from app.core.config import settings
from app.models.schemas import StockData, PrixData


async def get_stock(produit: str, zone: str) -> StockData:
    if settings.DATA_MODE == "mock":
        from app.data.mock_provider import get_mock_stock
        return get_mock_stock(produit, zone)
    else:
        from app.data.api_provider import get_api_stock
        return await get_api_stock(produit, zone)


async def get_prix(produit: str, zone: str) -> PrixData:
    if settings.DATA_MODE == "mock":
        from app.data.mock_provider import get_mock_prix
        return get_mock_prix(produit, zone)
    else:
        from app.data.api_provider import get_api_prix
        return await get_api_prix(produit, zone)


async def get_produits() -> list[str]:
    from app.data.mock_provider import get_all_produits
    return get_all_produits()


async def get_zones() -> list[str]:
    from app.data.mock_provider import get_all_zones
    return get_all_zones()