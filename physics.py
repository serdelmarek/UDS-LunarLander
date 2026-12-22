"""Jednoduchá Eulerova fyzika s výpočtom v každom časovom kroku a konečnou spotrebou paliva."""

import math

import config
from controls import Controls
from lander import Lander


def step_physics(	
    lander: Lander,
    controls: Controls,
    gravity: float = config.DEFAULT_GRAVITY,
    thrust_amount: float = config.DEFAULT_THRUST_AMOUNT,
    rotate_speed: float = config.ROTATE_SPEED,
    fuel_consumption: float = config.FUEL_CONSUMPTION,
    canvas_width: int = config.CANVAS_WIDTH,
) -> None:
    """Posuňte polohu, rýchlosť, uhol a množstvo paliva pristávacieho modulu o jeden jednoduchý krok."""
    # 1. Otáčanie pomocou ovládacích prvkov vľavo/vpravo
    if controls.left and not controls.right:
        lander.angle -= rotate_speed
    elif controls.right and not controls.left:
        lander.angle += rotate_speed
    lander.normalize_angle()

    # 2. Konštantná gravitácia smerom nadol (obrazovka Y rastie smerom nadol)
    lander.vy += gravity

    # 3. Hlavný motor tlačí na prednú časť pristávacieho modulu, kým je k dispozícii palivo.
    if controls.thrust and lander.fuel > 0:
        rad = math.radians(lander.angle)
        lander.vx += math.sin(rad) * thrust_amount
        lander.vy -= math.cos(rad) * thrust_amount
        lander.fuel = max(0.0, lander.fuel - fuel_consumption)
        lander.thrusting = True
    else:
        lander.thrusting = False

    # 4. Aktualizácia pozície
    lander.x += lander.vx
    lander.y += lander.vy

    # 5. Udržujte pristávací modul v rámci ľavého, pravého a horného okraja plátna
    half_w = lander.width / 2
    half_h = lander.height / 2

    if lander.x < half_w:
        lander.x = half_w
        lander.vx = 0.0
    elif lander.x > canvas_width - half_w:
        lander.x = canvas_width - half_w
        lander.vx = 0.0

    if lander.y < half_h:
        lander.y = half_h
        lander.vy = max(0.0, lander.vy)
