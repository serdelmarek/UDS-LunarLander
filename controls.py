"""Jednoduché spracovanie vstupov z klávesnice a tlačidiel pre hru Lunar Lander."""


class Controls:
    """Trieda uchovávajúca a spravujúca aktuálny stav ovládania modulu."""

    def __init__(self) -> None:
        """Inicializuje všetky ovládacie prvky do neaktívneho stavu."""
        self.left = False
        self.right = False
        self.thrust = False

    def reset(self) -> None:
        """Uvoľní všetky ovládacie prvky pohybu."""
        self.left = False
        self.right = False
        self.thrust = False

    def on_key_press(self, keysym: str) -> None:
        """Spracuje stlačenie klávesu a aktivuje príslušný pohyb.

        Podporované klávesy:
            - šípka vľavo / 'j': pohyb vľavo
            - šípka vpravo / 'l': pohyb vpravo
            - šípka hore / 'k': zapnutie ťahu motora
        """
        key = keysym.lower()
        if key in ("left", "j"):
            self.left = True
        elif key in ("right", "l"):
            self.right = True
        elif key in ("up", "k"):
            self.thrust = True

    def on_key_release(self, keysym: str) -> None:
        """Spracuje uvoľnenie klávesu a deaktivuje príslušný pohyb."""
        key = keysym.lower()
        if key in ("left", "j"):
            self.left = False
        elif key in ("right", "l"):
            self.right = False
        elif key in ("up", "k"):
            self.thrust = False

    def set_left(self, active: bool) -> None:
        """Nastaví stav pohybu vľavo (napr. cez tlačidlo na obrazovke)."""
        self.left = active

    def set_right(self, active: bool) -> None:
        """Nastaví stav pohybu vpravo (napr. cez tlačidlo na obrazovke)."""
        self.right = active

    def set_thrust(self, active: bool) -> None:
        """Nastaví stav hlavného ťahu motora (napr. cez tlačidlo na obrazovke)."""
        self.thrust = active

    def active_labels(self) -> str:
        """Vráti textový reťazec s názvami práve aktívnych ovládacích prvkov."""
        active = []
        if self.left:
            active.append("VĽAVO")
        if self.thrust:
            active.append("ŤAH")
        if self.right:
            active.append("VPRAVO")
        return ", ".join(active) if active else "žiadne"