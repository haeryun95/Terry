"""Minimal companion state for Terry 0.1."""
from __future__ import annotations


def clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, v))


class CompanionState:
    """Compatibility state for the reused desktop character engine."""

    def __init__(self) -> None:
        self.companion_name = "테리"
        self.user_name = "고요"
        self.lang = "ko"
        self.last_face = "normal"

        # Kept for animation compatibility. These will later become
        # relationship/personality state instead of game stats.
        self.energy = 100.0
        self.max_energy = 100.0
        self.hunger = 100.0
        self.fun = 70.0
        self.mood = 70.0

    def apply_delta(self, delta: dict) -> None:
        for key, value in (delta or {}).items():
            try:
                amount = float(value)
            except (TypeError, ValueError):
                continue
            if key == "energy":
                self.energy = clamp(self.energy + amount)
            elif key == "hunger":
                self.hunger = clamp(self.hunger + amount)
            elif key == "fun":
                self.fun = clamp(self.fun + amount)
            elif key == "mood":
                self.mood = clamp(self.mood + amount)
