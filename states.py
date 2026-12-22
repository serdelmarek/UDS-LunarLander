"""Definícia stavov simulácie, ich farieb a pomocných funkcií pre hru Lunar Lander."""


class SimState:
    """Trieda obsahujúca všetky možné stavy simulácie."""

    READY = "PRIPRAVENÝ"
    RUNNING = "BEŽÍ"
    PAUSED = "POZASTAVENÝ"
    LANDED = "PRISTÁL"
    CRASHED = "HAVAROVAL"


STATE_COLORS = {
    SimState.READY: "#222222",
    SimState.RUNNING: "#1155aa",
    SimState.PAUSED: "#aa6600",
    SimState.LANDED: "#118833",
    SimState.CRASHED: "#cc2222",
}


def is_finished(state: str) -> bool:
    """Vráti True, ak sa let skončil pristátím alebo haváriou.

    Parametre:
        state: Aktuálny stav simulácie.
    """
    return state in (SimState.LANDED, SimState.CRASHED)


def can_step(state: str) -> bool:
    """Vráti True, ak sa simulácia môže posunúť o jeden krok (tick).

    Parametre:
        state: Aktuálny stav simulácie.
    """
    return state in (SimState.READY, SimState.RUNNING, SimState.PAUSED)