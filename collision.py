

import config
from lander import Lander
from states import SimState
from terrain import Terrain


def check_ground_collision(lander: Lander, terrain: Terrain) -> bool:
   
    half_w = lander.width / 2
    ground_y = terrain.get_highest_ground_y(lander.x - half_w, lander.x + half_w)
    return lander.get_bottom_y() >= ground_y


def snap_to_ground(lander: Lander, terrain: Terrain) -> None:
    
    half_w = lander.width / 2
    ground_y = terrain.get_highest_ground_y(lander.x - half_w, lander.x + half_w)
    lander.y = ground_y - lander.height / 2


def evaluate_landing(
    lander: Lander,
    terrain: Terrain,
    max_angle: float = config.MAX_LANDING_ANGLE,
    max_speed_x: float = config.MAX_LANDING_SPEED_X,
    max_speed_y: float = config.MAX_LANDING_SPEED_Y,
) -> tuple[str, str]:
    
    if not check_ground_collision(lander, terrain):
        return "NONE", ""

    snap_to_ground(lander, terrain)
    lander.thrusting = False

    half_w = lander.width / 2
    if not terrain.is_on_pad(lander.x, half_w):
        return SimState.CRASHED, "Minul modrú pristávaciu plošinu!"

    if abs(lander.angle) > max_angle:
        return SimState.CRASHED, f"Príliš veľký náklon ({lander.angle:.1f}°)!"

    if abs(lander.vx) > max_speed_x or abs(lander.vy) > max_speed_y:
        return (
            SimState.CRASHED,
            f"Prudký náraz (vx={lander.vx:.2f}, vy={lander.vy:.2f})!",
        )

    return SimState.LANDED, "Úspešné pristátie na plošine!"
