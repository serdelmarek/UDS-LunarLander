

import math
import tkinter as tk

import config


class Lander:
    def __init__(
        self,
        start_x: float = config.CANVAS_WIDTH / 2,
        start_y: float = config.START_Y,
    ) -> None:
        self.width = config.LANDER_WIDTH
        self.height = config.LANDER_HEIGHT
        self.max_fuel = config.MAX_FUEL

        self.x = start_x
        self.y = start_y
        self.vx = 0.0
        self.vy = 0.0
        self.angle = 0.0       
        self.fuel = self.max_fuel
        self.thrusting = False

    def reset(
        self,
        start_x: float = config.CANVAS_WIDTH / 2,
        start_y: float = config.START_Y,
    ) -> None:
        """Reset the lander to its starting conditions."""
        self.x = start_x
        self.y = start_y
        self.vx = 0.0
        self.vy = 0.0
        self.angle = 0.0
        self.fuel = self.max_fuel
        self.thrusting = False

    def normalize_angle(self) -> None:
       
        while self.angle > 180.0:
            self.angle -= 360.0
        while self.angle < -180.0:
            self.angle += 360.0

    def get_bottom_y(self) -> float:
        
        return self.y + self.height / 2

    def _rotate_point(self, local_x: float, local_y: float) -> tuple[float, float]:
        
        rad = math.radians(self.angle)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        world_x = self.x + (local_x * cos_a - local_y * sin_a)
        world_y = self.y + (local_x * sin_a + local_y * cos_a)
        return world_x, world_y

    def draw(self, canvas: tk.Canvas) -> None:
        
       
        if self.thrusting and self.fuel > 0:
            flame_pts = [
                self._rotate_point(-6, 5),
                self._rotate_point(6, 5),
                self._rotate_point(0, 20),
            ]
            flat_flame = [coord for pt in flame_pts for coord in pt]
            canvas.create_polygon(flat_flame, fill=config.COLOR_FLAME, outline="")

        
        body_pts = [
            self._rotate_point(-7, -10),
            self._rotate_point(7, -10),
            self._rotate_point(11, 4),
            self._rotate_point(-11, 4),
        ]
        flat_body = [coord for pt in body_pts for coord in pt]
        canvas.create_polygon(flat_body, fill=config.COLOR_LANDER, outline="")

       
        legs = [
            ((-11, 4), (-14, 12)),
            ((0, 4), (0, 12)),
            ((11, 4), (14, 12)),
        ]
        for start, end in legs:
            x1, y1 = self._rotate_point(*start)
            x2, y2 = self._rotate_point(*end)
            canvas.create_line(x1, y1, x2, y2, fill=config.COLOR_LANDER, width=3)
