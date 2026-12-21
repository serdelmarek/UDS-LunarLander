"""Grafické používateľské rozhranie aplikácie Lunar Lander."""

import tkinter as tk

import config


class LunarLanderApp:
    """Hlavné okno aplikácie Lunar Lander."""

    def __init__(self) -> None:
        """Inicializuje okno a vytvorí jeho prvky."""
        self.root = tk.Tk()
        self.root.title("Lunárny pristávací modul")
        self.root.resizable(False, False)

        self.ticks = 0
        self.status_text = "PRIPRAVENÝ"

        self._build_layout()

    def _build_layout(self) -> None:
        """Vytvorí horný panel, ovládacie tlačidlá a kresliace plátno."""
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

        self.canvas = tk.Canvas(
            body,
            width=config.CANVAS_WIDTH,
            height=config.CANVAS_HEIGHT,
            bg=config.COLOR_BG,
            highlightthickness=0,
        )
        self.canvas.pack(side=tk.LEFT)

        self.canvas.create_text(
            config.CANVAS_WIDTH // 2,
            config.CANVAS_HEIGHT // 2,
            text="Plátno lunárneho modulu je pripravené",
            fill="white",
            font=("Arial", 14),
        )

    def setup(self) -> None:
        """Obnoví počet tikov a stav aplikácie do pôvodného nastavenia."""
        self.ticks = 0
        self.status_text = "PRIPRAVENÝ"
        self.ticks_label.config(text=f"Tiky: {self.ticks}")
        self.state_label.config(text=f"Stav: {self.status_text}")

    def toggle_go(self) -> None:
        """Prepne stav aplikácie medzi spusteným a pozastaveným režimom."""
        self.status_text = (
            "PREBIEHA" if self.status_text != "PREBIEHA" else "POZASTAVENÉ"
        )
        self.state_label.config(text=f"Stav: {self.status_text}")

    def run(self) -> None:
        """Spustí hlavnú udalostnú slučku okna."""
        self.root.mainloop()
