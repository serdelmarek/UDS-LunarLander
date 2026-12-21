"""Grafické používateľské rozhranie aplikácie Lunar Lander."""

import tkinter as tk

import config
from collision import check_ground_collision, snap_to_ground
from controls import Controls
from lander import Lander
from physics import step_physics
from terrain import Terrain


class LunarLanderApp:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Lunárny pristávací modul")
        self.root.resizable(False, False)

        self.ticks = 0
        self.elapsed_time = 0.0
        self.status_text = "PRIPRAVENÝ"
        self.loop_id: str | None = None

        self.controls = Controls()
        self.terrain = Terrain()
        self.lander = Lander()

        self._build_layout()
        self._bind_keys()
        self.update_readouts()
        self.redraw()

    def _build_layout(self) -> None:
        top_bar = tk.Frame(self.root, bg=config.COLOR_PANEL, padx=10, pady=6)
        top_bar.pack(side=tk.TOP, fill=tk.X)

        tk.Label(
            top_bar,
            text="Simulácia lunárneho pristávacieho modulu",
            font=("Arial", 11, "bold"),
            bg=config.COLOR_PANEL,
        ).pack(side=tk.LEFT)

        self.ticks_label = tk.Label(
            top_bar,
            text=f"Tiky: {self.ticks}",
            font=("Arial", 10),
            bg=config.COLOR_PANEL,
        )
        self.ticks_label.pack(side=tk.RIGHT, padx=(12, 0))

        self.time_label = tk.Label(
            top_bar,
            text=f"Čas: {self.elapsed_time:.1f} s",
            font=("Arial", 10),
            bg=config.COLOR_PANEL,
        )
        self.time_label.pack(side=tk.RIGHT, padx=(12, 0))

        self.state_label = tk.Label(
            top_bar,
            text=f"Stav: {self.status_text}",
            font=("Arial", 10, "bold"),
            bg=config.COLOR_PANEL,
        )
        self.state_label.pack(side=tk.RIGHT)

        body = tk.Frame(self.root)
        body.pack(side=tk.TOP, fill=tk.BOTH)

        self.panel = tk.Frame(
            body,
            width=235,
            bg=config.COLOR_PANEL,
            padx=10,
            pady=10,
        )
        self.panel.pack(side=tk.LEFT, fill=tk.Y)
        self.panel.pack_propagate(False)

        btn_row = tk.Frame(self.panel, bg=config.COLOR_PANEL)
        btn_row.pack(fill=tk.X, pady=(0, 8))

        self.setup_btn = tk.Button(btn_row, text="Nastaviť (S)", width=10, command=self.setup)
        self.setup_btn.pack(side=tk.LEFT, padx=(0, 4))

        self.go_btn = tk.Button(btn_row, text="Štart (G)", width=10, command=self.toggle_go)
        self.go_btn.pack(side=tk.LEFT)

        instructions = (
            "Pristávajte na modrej pristávacej ploche!\n"
            "Musíte pristáť rovno\n"
            "a veľmi jemne."
        )
        tk.Label(
            self.panel,
            text=instructions,
            justify=tk.LEFT,
            bg=config.COLOR_PANEL,
            font=("Arial", 9),
        ).pack(anchor="w", pady=8)

        ctrl_row = tk.Frame(self.panel, bg=config.COLOR_PANEL)
        ctrl_row.pack(fill=tk.X, pady=(6, 4))

        left_btn = tk.Button(ctrl_row, text="Vľavo\n(J / ←)", width=7)
        left_btn.pack(side=tk.LEFT, padx=(0, 2))
        left_btn.bind("<ButtonPress-1>", lambda _e: self._button_control("left", True))
        left_btn.bind("<ButtonRelease-1>", lambda _e: self._button_control("left", False))

        thrust_btn = tk.Button(ctrl_row, text="Ťah\n(K / ↑)", width=7)
        thrust_btn.pack(side=tk.LEFT, padx=2)
        thrust_btn.bind("<ButtonPress-1>", lambda _e: self._button_control("thrust", True))
        thrust_btn.bind("<ButtonRelease-1>", lambda _e: self._button_control("thrust", False))

        right_btn = tk.Button(ctrl_row, text="Vpravo\n(L / →)", width=7)
        right_btn.pack(side=tk.LEFT, padx=(2, 0))
        right_btn.bind("<ButtonPress-1>", lambda _e: self._button_control("right", True))
        right_btn.bind("<ButtonRelease-1>", lambda _e: self._button_control("right", False))

        self.readout_label = tk.Label(
            self.panel,
            text="",
            justify=tk.LEFT,
            bg=config.COLOR_PANEL,
            font=("Consolas", 9),
        )
        self.readout_label.pack(anchor="w", pady=(10, 0))

        self.canvas = tk.Canvas(
            body,
            width=config.CANVAS_WIDTH,
            height=config.CANVAS_HEIGHT,
            bg=config.COLOR_BG,
            highlightthickness=0,
        )
        self.canvas.pack(side=tk.LEFT)

    def _bind_keys(self) -> None:
        self.root.bind("<KeyPress>", self._on_key_press)
        self.root.bind("<KeyRelease>", self._on_key_release)

    def _on_key_press(self, event: tk.Event) -> None:
        key = event.keysym.lower()
        if key == "s":
            self.setup()
            return
        if key == "g":
            self.toggle_go()
            return
        self.controls.on_key_press(event.keysym)

    def _on_key_release(self, event: tk.Event) -> None:
        self.controls.on_key_release(event.keysym)

    def _button_control(self, name: str, active: bool) -> None:
        if name == "left":
            self.controls.set_left(active)
        elif name == "right":
            self.controls.set_right(active)
        elif name == "thrust":
            self.controls.set_thrust(active)

    def _cancel_loop(self) -> None:
        if self.loop_id is not None:
            self.root.after_cancel(self.loop_id)
            self.loop_id = None

    def setup(self) -> None:
        self._cancel_loop()
        self.ticks = 0
        self.elapsed_time = 0.0
        self.status_text = "PRIPRAVENÝ"
        self.controls.reset()
        self.terrain.generate(
            platform_width=config.DEFAULT_PLATFORM_WIDTH,
            bumpiness=config.DEFAULT_TERRAIN_BUMPINESS,
        )
        self.lander.reset()
        self.update_readouts()
        self.redraw()

    def toggle_go(self) -> None:
        if self.status_text == "PRISTÁTIE":
            return
        if self.status_text == "PREBIEHA":
            self._cancel_loop()
            self.status_text = "POZASTAVENÉ"
        else:
            self.status_text = "PREBIEHA"
            self._schedule_next_tick()
        self.update_readouts()

    def _schedule_next_tick(self) -> None:
        delay_ms = max(10, int(1000 / config.DEFAULT_MODEL_SPEED))
        self.loop_id = self.root.after(delay_ms, self._tick)

    def _tick(self) -> None:
        self.loop_id = None
        if self.status_text != "PREBIEHA":
            return

        step_physics(self.lander, self.controls)
        self.ticks += 1
        self.elapsed_time += 1.0 / config.DEFAULT_MODEL_SPEED

        if check_ground_collision(self.lander, self.terrain):
            snap_to_ground(self.lander, self.terrain)
            self.lander.thrusting = False
            self.status_text = "PRISTÁTIE"
            self.update_readouts()
            self.redraw()
            return

        self.update_readouts()
        self.redraw()
        self._schedule_next_tick()

    def update_readouts(self) -> None:
        ground_y = self.terrain.get_ground_y(self.lander.x)
        altitude = max(0.0, ground_y - self.lander.get_bottom_y())
        self.ticks_label.config(text=f"Tiky: {self.ticks}")
        self.time_label.config(text=f"Čas: {self.elapsed_time:.1f} s")
        self.state_label.config(text=f"Stav: {self.status_text}")
        self.readout_label.config(
            text=(
                f"Uhol:       {self.lander.angle:6.1f}°\n"
                f"Rýchlosť X: {self.lander.vx:6.2f}\n"
                f"Rýchlosť Y: {self.lander.vy:6.2f}\n"
                f"Výška:      {altitude:6.1f} px"
            )
        )

    def redraw(self) -> None:
        self.canvas.delete("all")
        self.terrain.draw(self.canvas)
        self.lander.draw(self.canvas)

    def run(self) -> None:
        self.root.mainloop()
