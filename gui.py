"""Grafické používateľské rozhranie aplikácie Lunar Lander."""

import tkinter as tk

import config
from collision import evaluate_landing
from controls import Controls
from lander import Lander
from physics import step_physics
from states import STATE_COLORS, SimState, can_step, is_finished
from terrain import Terrain


STATE_LABELS = {
    SimState.READY: "PRIPRAVENÝ",
    SimState.RUNNING: "PREBIEHA",
    SimState.PAUSED: "POZASTAVENÉ",
    SimState.LANDED: "PRISTÁTIE",
    SimState.CRASHED: "HAVÁRIA",
}


class LunarLanderApp:
    """Grafické rozhranie a riadiaca slučka simulácie pristátia."""

    def __init__(self) -> None:
        """Vytvorí okno, inicializuje simuláciu a vykreslí jej počiatočný stav."""
        self.root = tk.Tk()
        self.root.title("Lunárny pristávací modul")
        self.root.resizable(False, False)

        self.ticks = 0
        self.elapsed_time = 0.0
        self.state = SimState.READY
        self.result_message = ""
        self.loop_id: str | None = None

        self.controls = Controls()
        self.terrain = Terrain()
        self.lander = Lander()

        # Nastaviteľné parametre simulácie.
        self.platform_width_var = tk.IntVar(value=config.DEFAULT_PLATFORM_WIDTH)
        self.bumpiness_var = tk.IntVar(value=config.DEFAULT_TERRAIN_BUMPINESS)
        self.thrust_var = tk.DoubleVar(value=config.DEFAULT_THRUST_AMOUNT)
        self.gravity_var = tk.DoubleVar(value=config.DEFAULT_GRAVITY)
        self.speed_var = tk.IntVar(value=config.DEFAULT_MODEL_SPEED)

        self._build_layout()
        self._bind_keys()
        self.update_readouts()
        self.redraw()

    def _build_layout(self) -> None:
        """Vytvorí ovládací panel, informačné ukazovatele a plochu simulácie."""
        # Horný panel: rýchlosť simulácie, čas, počet tikov a stav.
        top_bar = tk.Frame(self.root, bg=config.COLOR_PANEL, padx=10, pady=6)
        top_bar.pack(side=tk.TOP, fill=tk.X)

        tk.Label(
            top_bar,
            text="Rýchlosť simulácie:",
            font=("Arial", 9),
            bg=config.COLOR_PANEL,
        ).pack(side=tk.LEFT)

        tk.Scale(
            top_bar,
            from_=10,
            to=60,
            orient=tk.HORIZONTAL,
            variable=self.speed_var,
            length=180,
            showvalue=True,
            bg=config.COLOR_PANEL,
            highlightthickness=0,
        ).pack(side=tk.LEFT, padx=(4, 16))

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
            text=f"Stav: {STATE_LABELS[self.state]}",
            font=("Arial", 10, "bold"),
            bg=config.COLOR_PANEL,
            fg=STATE_COLORS[self.state],
        )
        self.state_label.pack(side=tk.RIGHT)

        body = tk.Frame(self.root)
        body.pack(side=tk.TOP, fill=tk.BOTH)

        self.panel = tk.Frame(
            body,
            width=280,
            bg=config.COLOR_PANEL,
        )
        self.panel.pack(side=tk.LEFT, fill=tk.Y)
        self.panel.pack_propagate(False)

        self.panel_canvas = tk.Canvas(
            self.panel,
            width=260,
            bg=config.COLOR_PANEL,
            highlightthickness=0,
        )
        panel_scrollbar = tk.Scrollbar(
            self.panel,
            orient=tk.VERTICAL,
            command=self.panel_canvas.yview,
        )
        self.panel_canvas.configure(yscrollcommand=panel_scrollbar.set)
        panel_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.panel_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.panel_content = tk.Frame(
            self.panel_canvas,
            bg=config.COLOR_PANEL,
            padx=10,
            pady=8,
        )
        self.panel_content_window = self.panel_canvas.create_window(
            (0, 0),
            window=self.panel_content,
            anchor="nw",
        )
        self.panel_content.bind(
            "<Configure>",
            lambda _event: self.panel_canvas.configure(
                scrollregion=self.panel_canvas.bbox("all")
            ),
        )
        self.panel_canvas.bind(
            "<Configure>",
            lambda event: self.panel_canvas.itemconfigure(
                self.panel_content_window,
                width=event.width,
            ),
        )

        # Posuvníky terénu; ich hodnoty sa použijú pri nastavení simulácie.
        tk.Label(
            self.panel_content,
            text="Šírka plochy (stĺpce)",
            bg=config.COLOR_PANEL,
            font=("Arial", 9),
        ).pack(anchor="w")
        tk.Scale(
            self.panel_content,
            from_=4,
            to=20,
            orient=tk.HORIZONTAL,
            variable=self.platform_width_var,
            bg=config.COLOR_PANEL,
            highlightthickness=0,
        ).pack(fill=tk.X)

        tk.Label(
            self.panel_content,
            text="Členitosť terénu",
            bg=config.COLOR_PANEL,
            font=("Arial", 9),
        ).pack(anchor="w", pady=(4, 0))
        tk.Scale(
            self.panel_content,
            from_=0,
            to=8,
            orient=tk.HORIZONTAL,
            variable=self.bumpiness_var,
            bg=config.COLOR_PANEL,
            highlightthickness=0,
        ).pack(fill=tk.X)

        # Tlačidlá Nastaviť, Štart a Krok.
        btn_row = tk.Frame(self.panel_content, bg=config.COLOR_PANEL)
        btn_row.pack(fill=tk.X, pady=(8, 6))

        self.setup_btn = tk.Button(btn_row, text="Nastaviť (S)", width=10, command=self.setup)
        self.setup_btn.pack(side=tk.LEFT, padx=(0, 2))

        self.go_btn = tk.Button(btn_row, text="Štart (G)", width=14, command=self.toggle_go)
        self.go_btn.pack(side=tk.LEFT, padx=2)

        self.step_btn = tk.Button(btn_row, text="Krok", width=5, command=self.step_once)
        self.step_btn.pack(side=tk.LEFT, padx=(2, 0))

        instructions = (
            "Pristávajte na modrej pristávacej ploche!\n"
            "Musíte pristáť rovno\n"
            "a veľmi jemne."
        )
        tk.Label(
            self.panel_content,
            text=instructions,
            justify=tk.LEFT,
            bg=config.COLOR_PANEL,
            font=("Arial", 9),
            wraplength=230,
        ).pack(anchor="w", pady=4)

        # Tlačidlá na otáčanie modulu a zapnutie motora.
        ctrl_row = tk.Frame(self.panel_content, bg=config.COLOR_PANEL)
        ctrl_row.pack(fill=tk.X, pady=(4, 4))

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

        # Posuvníky fyzikálnych parametrov, ktoré sa uplatňujú priebežne.
        tk.Label(
            self.panel_content,
            text="Sila ťahu",
            bg=config.COLOR_PANEL,
            font=("Arial", 9),
        ).pack(anchor="w", pady=(6, 0))
        tk.Scale(
            self.panel_content,
            from_=0.05,
            to=0.35,
            resolution=0.01,
            orient=tk.HORIZONTAL,
            variable=self.thrust_var,
            bg=config.COLOR_PANEL,
            highlightthickness=0,
        ).pack(fill=tk.X)

        tk.Label(
            self.panel_content,
            text="Gravitácia",
            bg=config.COLOR_PANEL,
            font=("Arial", 9),
        ).pack(anchor="w", pady=(4, 0))
        tk.Scale(
            self.panel_content,
            from_=0.01,
            to=0.10,
            resolution=0.005,
            orient=tk.HORIZONTAL,
            variable=self.gravity_var,
            bg=config.COLOR_PANEL,
            highlightthickness=0,
        ).pack(fill=tk.X)

        # Ukazovateľ paliva.
        tk.Label(self.panel_content, text="Palivo:", bg=config.COLOR_PANEL, font=("Arial", 9, "bold")).pack(
            anchor="w", pady=(8, 2)
        )
        self.fuel_bar = tk.Canvas(self.panel_content, width=210, height=14, bg="#333333", highlightthickness=0)
        self.fuel_bar.pack(anchor="w")

        self.readout_label = tk.Label(
            self.panel_content,
            text="",
            justify=tk.LEFT,
            bg=config.COLOR_PANEL,
            font=("Consolas", 9),
        )
        self.readout_label.pack(anchor="w", pady=(6, 0))

        self.canvas = tk.Canvas(
            body,
            width=config.CANVAS_WIDTH,
            height=config.CANVAS_HEIGHT,
            bg=config.COLOR_BG,
            highlightthickness=0,
        )
        self.canvas.pack(side=tk.LEFT)

    def _bind_keys(self) -> None:
        """Naviaže spracovanie stlačenia a uvoľnenia klávesov na okno."""
        self.root.bind("<KeyPress>", self._on_key_press)
        self.root.bind("<KeyRelease>", self._on_key_release)

    def _on_key_press(self, event: tk.Event) -> None:
        """Spracuje stlačenie klávesu na nastavenie, štart alebo ovládanie."""
        key = event.keysym.lower()
        if key == "s":
            self.setup()
            return
        if key in ("g", "space"):
            self.toggle_go()
            return
        self.controls.on_key_press(event.keysym)

    def _on_key_release(self, event: tk.Event) -> None:
        """Oznámi ovládacím prvkom uvoľnenie klávesu."""
        self.controls.on_key_release(event.keysym)

    def _button_control(self, name: str, active: bool) -> None:
        """Nastaví stav ovládania podľa stlačenia alebo uvoľnenia tlačidla."""
        if name == "left":
            self.controls.set_left(active)
        elif name == "right":
            self.controls.set_right(active)
        elif name == "thrust":
            self.controls.set_thrust(active)

    def _cancel_loop(self) -> None:
        """Zruší naplánovaný tik, ak je slučka simulácie aktívna."""
        if self.loop_id is not None:
            self.root.after_cancel(self.loop_id)
            self.loop_id = None

    def setup(self) -> None:
        """Obnoví simuláciu a vygeneruje terén podľa aktuálnych nastavení."""
        self._cancel_loop()
        self.ticks = 0
        self.elapsed_time = 0.0
        self.state = SimState.READY
        self.result_message = ""
        self.controls.reset()
        self.terrain.generate(
            platform_width=self.platform_width_var.get(),
            bumpiness=self.bumpiness_var.get(),
        )
        self.lander.reset()
        self.go_btn.config(text="Štart (G)")
        self.update_readouts()
        self.redraw()

    def toggle_go(self) -> None:
        """Spustí simuláciu alebo pozastaví či obnoví jej priebeh."""
        if is_finished(self.state):
            return
        if self.state == SimState.RUNNING:
            self._cancel_loop()
            self.state = SimState.PAUSED
            self.go_btn.config(text="Pokračovať (G)")
        else:
            self.state = SimState.RUNNING
            self.go_btn.config(text="Pozastaviť (G)")
            self._schedule_next_tick()
        self.update_readouts()
        self.redraw()

    def step_once(self) -> None:
        """Posunie simuláciu presne o jeden tik a podľa potreby ju pozastaví."""
        if not can_step(self.state):
            return
        if self.state == SimState.RUNNING:
            self._cancel_loop()
            self.state = SimState.PAUSED
            self.go_btn.config(text="Pokračovať (G)")
        elif self.state == SimState.READY:
            self.state = SimState.PAUSED
            self.go_btn.config(text="Pokračovať (G)")
        self._advance_one_tick()

    def _schedule_next_tick(self) -> None:
        """Naplánuje ďalší tik s oneskorením odvodeným od nastavenej rýchlosti."""
        speed = max(1, self.speed_var.get())
        delay_ms = max(10, int(1000 / speed))
        self.loop_id = self.root.after(delay_ms, self._tick)

    def _advance_one_tick(self) -> None:
        """Vykoná jeden fyzikálny krok, vyhodnotí pristátie a obnoví zobrazenie."""
        step_physics(
            self.lander,
            self.controls,
            gravity=self.gravity_var.get(),
            thrust_amount=self.thrust_var.get(),
        )
        self.ticks += 1
        self.elapsed_time += 1.0 / max(1, self.speed_var.get())

        outcome, reason = evaluate_landing(self.lander, self.terrain)
        if outcome != "NONE":
            self.state = outcome
            self.result_message = reason
            self.go_btn.config(text="Štart (G)")

        self.update_readouts()
        self.redraw()

    def _tick(self) -> None:
        """Obslúži naplánovaný tik a naplánuje ďalší, ak simulácia pokračuje."""
        self.loop_id = None
        if self.state != SimState.RUNNING:
            return

        self._advance_one_tick()
        if self.state == SimState.RUNNING:
            self._schedule_next_tick()

    def update_readouts(self) -> None:
        """Aktualizuje stavové údaje, výšku, rýchlosti a ukazovateľ paliva."""
        ground_y = self.terrain.get_ground_y(self.lander.x)
        altitude = max(0.0, ground_y - self.lander.get_bottom_y())
        self.ticks_label.config(text=f"Tiky: {self.ticks}")
        self.time_label.config(text=f"Čas: {self.elapsed_time:.1f} s")
        self.state_label.config(
            text=f"Stav: {STATE_LABELS[self.state]}",
            fg=STATE_COLORS.get(self.state, "#222222"),
        )
        self.readout_label.config(
            text=(
                f"Uhol:       {self.lander.angle:6.1f}°\n"
                f"Rýchlosť X: {self.lander.vx:6.2f}\n"
                f"Rýchlosť Y: {self.lander.vy:6.2f}\n"
                f"Výška:      {altitude:6.1f} px\n"
                f"Palivo:     {self.lander.fuel:6.1f}"
            )
        )
        self._draw_fuel_bar()

    def _draw_fuel_bar(self) -> None:
        """Vykreslí množstvo zostávajúceho paliva a zvolí jeho farebnú úroveň."""
        self.fuel_bar.delete("all")
        ratio = self.lander.fuel / self.lander.max_fuel if self.lander.max_fuel > 0 else 0.0
        bar_w = int(210 * max(0.0, min(1.0, ratio)))
        if ratio > 0.4:
            color = "#44cc55"
        elif ratio > 0.15:
            color = "#eecc22"
        else:
            color = "#ee3322"
        if bar_w > 0:
            self.fuel_bar.create_rectangle(0, 0, bar_w, 14, fill=color, outline="")

    def _draw_banner(self, title: str, subtitle: str, color: str) -> None:
        """Vykreslí na plátno oznamovací panel s nadpisom a doplňujúcim textom."""
        cx = config.CANVAS_WIDTH // 2
        cy = 120
        self.canvas.create_rectangle(cx - 210, cy - 42, cx + 210, cy + 42, fill="#111111", outline=color, width=2)
        self.canvas.create_text(cx, cy - 14, text=title, fill=color, font=("Arial", 16, "bold"))
        self.canvas.create_text(cx, cy + 16, text=subtitle, fill="white", font=("Arial", 10))

    def redraw(self) -> None:
        """Prekreslí terén, pristávací modul a oznam zodpovedajúci stavu."""
        self.canvas.delete("all")
        self.terrain.draw(self.canvas)
        self.lander.draw(self.canvas)

        if self.state == SimState.READY and self.ticks == 0:
            self._draw_banner(
                "PRIPRAVENÝ",
                "Stlačte Štart (G) alebo Krok na začatie pristávania.",
                "#3388ff",
            )
        elif self.state == SimState.PAUSED:
            self._draw_banner(
                "POZASTAVENÉ",
                "Stlačte Štart (G / medzerník) na pokračovanie alebo Krok na posun o 1 tik.",
                "#ffaa00",
            )
        elif self.state == SimState.LANDED:
            self._draw_banner(
                "ÚSPEŠNÉ PRISTÁTIE!",
                f"{self.result_message} Stlačte Nastaviť (S) a skúste to znova.",
                config.COLOR_TEXT_OK,
            )
        elif self.state == SimState.CRASHED:
            self._draw_banner(
                "HAVÁRIA!",
                f"{self.result_message} Stlačte Nastaviť (S) a skúste to znova.",
                config.COLOR_TEXT_FAIL,
            )

    def run(self) -> None:
        """Spustí hlavnú slučku udalostí okna Tkinter."""
        self.root.mainloop()
