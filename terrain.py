

import random
import tkinter as tk

import config


class Terrain:
    def __init__(
        self,
        width: int = config.CANVAS_WIDTH,
        height: int = config.CANVAS_HEIGHT,
        column_width: int = config.COLUMN_WIDTH,
    ) -> None:
        self.width = width
        self.height = height
        self.column_width = column_width
        self.num_columns = width // column_width

        self.y_levels: list[float] = []
        self.pad_start_col = 0
        self.pad_width_cols = config.DEFAULT_PLATFORM_WIDTH
        self.pad_y = height - 100

        self.generate(
            platform_width=config.DEFAULT_PLATFORM_WIDTH,
            bumpiness=config.DEFAULT_TERRAIN_BUMPINESS,
        )

    @property
    def pad_x_start(self) -> float:
        return self.pad_start_col * self.column_width

    @property
    def pad_x_end(self) -> float:
        return (self.pad_start_col + self.pad_width_cols) * self.column_width

    def generate(
        self,
        platform_width: int = config.DEFAULT_PLATFORM_WIDTH,
        bumpiness: float = config.DEFAULT_TERRAIN_BUMPINESS,
        seed: int | None = None,
    ) -> None:
        """generovanie hor a vyrovnanie povrchu pre pristatie"""
        rng = random.Random(seed)

        
        min_y = int(self.height * 0.52)   # najvyssi bod
        max_y = int(self.height * 0.92)   # najnizsi bod

        
        current_y = rng.uniform(min_y + 40, max_y - 40)
        step_size = max(0.0, float(bumpiness)) * 4.0

        self.y_levels = []
        for _ in range(self.num_columns):
            if step_size > 0:
                current_y += rng.uniform(-step_size, step_size)
            current_y = max(min_y, min(max_y, current_y))
            self.y_levels.append(current_y)

        # nahodny vyber pristavacej plochy mimo okrajov obrazovky
        self.pad_width_cols = max(2, min(int(platform_width), self.num_columns - 4))
        margin = min(6, (self.num_columns - self.pad_width_cols) // 2)
        max_start = self.num_columns - self.pad_width_cols - margin
        self.pad_start_col = rng.randint(margin, max(margin, max_start))

        # zarovnanie pristavacej plochy 
        pad_y = self.y_levels[self.pad_start_col]
        self.pad_y = max(min_y + 30, min(max_y - 10, pad_y))
        for col in range(self.pad_start_col, self.pad_start_col + self.pad_width_cols):
            self.y_levels[col] = self.pad_y

    def get_ground_y(self, x: float) -> float:
        """Return the ground surface Y coordinate at horizontal position x."""
        col = int(x // self.column_width)
        col = max(0, min(self.num_columns - 1, col))
        return self.y_levels[col]

    def get_highest_ground_y(self, x_left: float, x_right: float) -> float:
        
        start_col = max(0, min(self.num_columns - 1, int(x_left // self.column_width)))
        end_col = max(0, min(self.num_columns - 1, int(x_right // self.column_width)))
        if end_col < start_col:
            start_col, end_col = end_col, start_col
        return min(self.y_levels[start_col : end_col + 1])

    def is_on_pad(self, x: float, half_width: float) -> bool:
        """true ak pristal oboma nohami na plosinu"""
        return (x - half_width) >= self.pad_x_start and (x + half_width) <= self.pad_x_end

    def draw(self, canvas: tk.Canvas) -> None:
        """vsetko sedym okrem pristavacej plosiny(modre)"""
        for col, y_top in enumerate(self.y_levels):
            x1 = col * self.column_width
            x2 = x1 + self.column_width
            canvas.create_rectangle(
                x1,
                y_top,
                x2,
                self.height,
                fill=config.COLOR_TERRAIN,
                outline="",
            )

        # pristavacia plocha namodro
        canvas.create_rectangle(
            self.pad_x_start,
            self.pad_y,
            self.pad_x_end,
            self.pad_y + 8,
            fill=config.COLOR_PAD,
            outline="",
        )
