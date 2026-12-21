"""Jednoduché konfiguračné konštanty a predvolené hodnoty pre Lunar Lander."""

# Poloha plátna a terénu
CANVAS_WIDTH = 800
CANVAS_HEIGHT = 500
COLUMN_WIDTH = 8

# Rozmery pristávacieho modulu (pixely)
LANDER_WIDTH = 28
LANDER_HEIGHT = 24
START_Y = 50

# Predvolené parametre simulácie (inšpirované NetLogo Obrázok 1)
DEFAULT_PLATFORM_WIDTH = 10      # v terénnych stĺpcoch (10 * 8 = 80 px)
DEFAULT_TERRAIN_BUMPINESS = 2    # 0 = rovný, vyžšia hodnota = hrboľatejšie
DEFAULT_THRUST_AMOUNT = 0.15     # px za tik^2
DEFAULT_GRAVITY = 0.03           # px za tik^2
DEFAULT_MODEL_SPEED = 30         # tikov za sekundu
ROTATE_SPEED = 4.0               # uhly za tik

# Palivo
MAX_FUEL = 100.0
FUEL_CONSUMPTION = 0.5           # palivové jednotky za ťahový tik

# Limity pre bezpečné pristátie
MAX_LANDING_ANGLE = 15.0         # maximálny uhol pristátia
MAX_LANDING_SPEED_X = 1.5        # px za tik
MAX_LANDING_SPEED_Y = 2.0        # px za tik

# Farby
COLOR_BG = "#000000"
COLOR_TERRAIN = "#808080"
COLOR_PAD = "#3388ff"
COLOR_LANDER = "#ee3322"
COLOR_FLAME = "#ffaa00"
COLOR_TEXT_OK = "#44dd66"
COLOR_TEXT_FAIL = "#ff5544"
COLOR_PANEL = "#e8e8e8"
