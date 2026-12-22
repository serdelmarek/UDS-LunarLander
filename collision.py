"""Jednoduchá detekcia kolízie s terénom pre hru Lunar Lander."""

from lander import Lander
from terrain import Terrain


def check_ground_collision(lander: Lander, terrain: Terrain) -> bool:
    """Vráti True, keď sa spodná časť modulu dotkne terénu alebo prejde cez neho.

    Parametre:
        lander: Inštancia pristávacieho modulu.
        terrain: Inštancia herného terénu.
    """
    half_w = lander.width / 2
    ground_y = terrain.get_highest_ground_y(lander.x - half_w, lander.x + half_w)
    return lander.get_bottom_y() >= ground_y


def snap_to_ground(lander: Lander, terrain: Terrain) -> None:
    """Umiestni modul presne na povrch terénu tak, aby sa nohy nezaborili.

    Parametre:
        lander: Inštancia pristávacieho modulu.
        terrain: Inštancia herného terénu.
    """
    half_w = lander.width / 2
    ground_y = terrain.get_highest_ground_y(lander.x - half_w, lander.x + half_w)
    lander.y = ground_y - lander.height / 2