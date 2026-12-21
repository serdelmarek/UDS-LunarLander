"""Lunar Lander – jednoduchá simulácia v jazyku Python s využitím knižnice Tkinter.

Vychádza z modelu Lunar Lander v prostredí NetLogo, ktorý je opísaný v dokumentácii 
k semestrálnemu projektu. Využíva výlučne moduly zo štandardnej knižnice jazyka Python.

Spustite pomocou:
    python main.py
"""

from gui import LunarLanderApp


def main() -> None:
    """Vytvorte a spustite GUI aplikáciu Lunar Lander."""
    app = LunarLanderApp()
    app.run()


if __name__ == "__main__":
    main()
