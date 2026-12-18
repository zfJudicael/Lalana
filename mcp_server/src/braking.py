"""Calculs simples de distance de réaction, freinage et arrêt."""

import math

GRAVITY = 9.81

SURFACES: dict[str, float] = {
    "sec": 0.70,
    "mouille": 0.40,
    "gravier": 0.45,
    "boue": 0.20,
}


def _get_friction(surface: str) -> float:
    key = surface.strip().lower()
    if key not in SURFACES:
        valid = ", ".join(SURFACES)
        raise ValueError(f"Surface inconnue '{surface}'. Valeurs possibles : {valid}.")
    return SURFACES[key]


def calculate_stopping_distance(
    speed_kmh: float,
    surface: str = "sec",
    reaction_time_s: float = 1.0,
) -> dict:
    """Calcule la distance de réaction, de freinage et d'arrêt totale."""
    if not 0.0 <= speed_kmh <= 300.0:
        raise ValueError("speed_kmh doit être compris entre 0 et 300.")
    if not 0.0 <= reaction_time_s <= 5.0:
        raise ValueError("reaction_time_s doit être compris entre 0 et 5.")

    mu = _get_friction(surface)
    speed_ms = speed_kmh / 3.6
    reaction_m = speed_ms * reaction_time_s
    braking_m = (speed_ms ** 2) / (2.0 * GRAVITY * mu)

    return {
        "speed_kmh": round(speed_kmh, 2),
        "speed_ms": round(speed_ms, 2),
        "surface": surface.strip().lower(),
        "friction_coefficient": mu,
        "reaction_time_s": round(reaction_time_s, 2),
        "reaction_distance_m": round(reaction_m, 2),
        "braking_distance_m": round(braking_m, 2),
        "stopping_distance_m": round(reaction_m + braking_m, 2),
    }


def calculate_max_safe_speed(
    available_distance_m: float,
    surface: str = "sec",
    reaction_time_s: float = 1.0,
) -> dict:
    """Calcule la vitesse maximale pour s'arrêter sur une distance donnée."""
    if not 0.0 <= available_distance_m <= 2000.0:
        raise ValueError("available_distance_m doit être compris entre 0 et 2000.")
    if not 0.0 <= reaction_time_s <= 5.0:
        raise ValueError("reaction_time_s doit être compris entre 0 et 5.")

    mu = _get_friction(surface)
    decel = GRAVITY * mu
    speed_ms = decel * (-reaction_time_s + math.sqrt(reaction_time_s ** 2 + (2.0 * available_distance_m) / decel))

    return {
        "available_distance_m": round(available_distance_m, 2),
        "surface": surface.strip().lower(),
        "friction_coefficient": mu,
        "reaction_time_s": round(reaction_time_s, 2),
        "max_speed_kmh": round(speed_ms * 3.6, 2),
    }
