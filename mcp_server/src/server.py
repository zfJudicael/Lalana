import argparse
import os

from fastmcp import FastMCP

from weather import get_current_weather, get_forecast
from braking import calculate_stopping_distance, calculate_max_safe_speed, SURFACES

mcp = FastMCP(
    name="Lalana MCP Server",
    instructions=(
        "Serveur MCP multi-domaines pour Lalana : "
        "calcul de distance de freinage/arrêt et météo à Madagascar (Open-Meteo)."
    ),
)


@mcp.tool()
def stopping_distance(
    speed_kmh: float,
    surface: str = "sec",
    reaction_time_s: float = 1.0,
) -> dict:
    """Calcule la distance de réaction, de freinage et d'arrêt (surfaces: sec, mouille, gravier, boue)."""
    return calculate_stopping_distance(
        speed_kmh=speed_kmh,
        surface=surface,
        reaction_time_s=reaction_time_s,
    )


@mcp.tool()
def max_safe_speed(
    available_distance_m: float,
    surface: str = "sec",
    reaction_time_s: float = 1.0,
) -> dict:
    """Calcule la vitesse maximale (km/h) pour s'arrêter sur une distance donnée."""
    return calculate_max_safe_speed(
        available_distance_m=available_distance_m,
        surface=surface,
        reaction_time_s=reaction_time_s,
    )


@mcp.tool()
async def get_madagascar_weather(city: str = "Antananarivo") -> dict:
    """Retourne la météo actuelle pour une ville de Madagascar via Open-Meteo."""
    return await get_current_weather(city=city)


@mcp.tool()
async def get_madagascar_forecast(city: str = "Antananarivo", days: int = 3) -> dict:
    """Retourne les prévisions météo sur 1 à 7 jours pour une ville de Madagascar."""
    return await get_forecast(city=city, days=days)


@mcp.resource("lalana://braking/surfaces")
def braking_surfaces() -> dict[str, float]:
    """Retourne les surfaces supportées et leur coefficient d'adhérence mu."""
    return SURFACES


@mcp.prompt()
def driving_safety_briefing(city: str = "Antananarivo", speed_kmh: float = 60.0) -> str:
    """Génère un prompt combinant météo locale et calcul de distance d'arrêt."""
    return (
        f"Vérifie d'abord la météo actuelle à {city} avec `get_madagascar_weather`, "
        f"déduis si la chaussée est `sec` ou `mouille`, puis calcule la distance d'arrêt "
        f"à {speed_kmh} km/h avec `stopping_distance`."
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Serveur FastMCP multi-domaines Lalana.")
    parser.add_argument(
        "--transport",
        choices=["streamable-http", "http", "stdio"],
        default=os.getenv("MCP_TRANSPORT", "streamable-http"),
    )
    parser.add_argument("--host", default=os.getenv("MCP_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.getenv("MCP_PORT", "8001")))
    parser.add_argument("--path", default=os.getenv("MCP_PATH", "/mcp"))
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    if args.transport == "stdio":
        mcp.run(transport="stdio")
    else:
        mcp.run(transport=args.transport, host=args.host, port=args.port, path=args.path)


if __name__ == "__main__":
    main()
