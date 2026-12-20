"""Client météo léger pour Madagascar via Open-Meteo (sans clé API)."""

import httpx

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
TIMEZONE = "Indian/Antananarivo"

WMO_FR: dict[int, str] = {
    0: "Ciel dégagé",
    1: "Principalement dégagé",
    2: "Partiellement nuageux",
    3: "Couvert",
    45: "Brouillard",
    48: "Brouillard givrant",
    51: "Bruine légère",
    53: "Bruine modérée",
    55: "Bruine dense",
    61: "Pluie faible",
    63: "Pluie modérée",
    65: "Pluie forte",
    80: "Averses faibles",
    81: "Averses modérées",
    82: "Averses violentes",
    95: "Orage",
    96: "Orage avec grêle",
    99: "Orage violent avec grêle",
}


def describe_weather(code: int) -> str:
    return WMO_FR.get(code, f"Code météo {code}")


async def _get_json(url: str, params: dict, client: httpx.AsyncClient | None) -> dict:
    if client is not None:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        return resp.json()

    async with httpx.AsyncClient(timeout=10.0) as http:
        resp = await http.get(url, params=params)
        resp.raise_for_status()
        return resp.json()


async def resolve_city(city: str, client: httpx.AsyncClient | None = None) -> dict:
    """Résout une ville à Madagascar via le géocodage Open-Meteo."""
    name = city.strip()
    if not name:
        raise ValueError("Le nom de la ville ne peut pas être vide.")

    data = await _get_json(
        GEOCODING_URL,
        {"name": name, "countryCode": "MG", "count": 1, "language": "fr"},
        client,
    )
    results = data.get("results") or []
    if not results:
        raise ValueError(f"Ville introuvable à Madagascar : '{city}'.")

    place = results[0]
    return {
        "name": place["name"],
        "region": place.get("admin1") or "Madagascar",
        "latitude": float(place["latitude"]),
        "longitude": float(place["longitude"]),
    }


async def get_current_weather(
    city: str = "Antananarivo",
    client: httpx.AsyncClient | None = None,
) -> dict:
    """Récupère la météo actuelle d'une ville de Madagascar."""
    loc = await resolve_city(city, client=client)
    data = await _get_json(
        FORECAST_URL,
        {
            "latitude": loc["latitude"],
            "longitude": loc["longitude"],
            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,wind_speed_10m,weather_code",
            "timezone": TIMEZONE,
        },
        client,
    )
    cur = data["current"]
    code = int(cur["weather_code"])

    return {
        "city": loc["name"],
        "region": loc["region"],
        "observed_at": cur["time"],
        "temperature_c": float(cur["temperature_2m"]),
        "apparent_temperature_c": float(cur["apparent_temperature"]),
        "humidity_percent": int(cur["relative_humidity_2m"]),
        "precipitation_mm": float(cur["precipitation"]),
        "wind_speed_kmh": float(cur["wind_speed_10m"]),
        "condition": describe_weather(code),
    }


async def get_forecast(
    city: str = "Antananarivo",
    days: int = 3,
    client: httpx.AsyncClient | None = None,
) -> dict:
    """Récupère les prévisions journalières (1 à 7 jours) d'une ville de Madagascar."""
    if not 1 <= days <= 7:
        raise ValueError("days doit être compris entre 1 et 7.")

    loc = await resolve_city(city, client=client)
    data = await _get_json(
        FORECAST_URL,
        {
            "latitude": loc["latitude"],
            "longitude": loc["longitude"],
            "daily": "weather_code,temperature_2m_min,temperature_2m_max,precipitation_sum,wind_speed_10m_max",
            "forecast_days": days,
            "timezone": TIMEZONE,
        },
        client,
    )
    daily = data["daily"]

    return {
        "city": loc["name"],
        "region": loc["region"],
        "days": [
            {
                "date": date,
                "condition": describe_weather(int(daily["weather_code"][i])),
                "temp_min_c": float(daily["temperature_2m_min"][i]),
                "temp_max_c": float(daily["temperature_2m_max"][i]),
                "precipitation_mm": float(daily["precipitation_sum"][i]),
                "wind_max_kmh": float(daily["wind_speed_10m_max"][i]),
            }
            for i, date in enumerate(daily["time"])
        ],
    }
