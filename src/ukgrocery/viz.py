"""Shared matplotlib style and save helper."""
from __future__ import annotations

import matplotlib.pyplot as plt

from .config import FIGURES

DARK = "#1B365D"
BLUE = "#2E6DB4"
LIGHT = "#8FB8E6"
ORANGE = "#E07B24"
RED = "#C0392B"
GREEN = "#2E8B57"
GREY = "#7F8C8D"
MODEL_COLOURS = {"rw": GREY, "ar": LIGHT, "sarima": BLUE, "adl": ORANGE, "ensemble": RED}


def set_style() -> None:
    plt.rcParams.update({
        "figure.figsize": (9, 4.2), "figure.dpi": 110, "savefig.dpi": 140, "savefig.bbox": "tight",
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25,
        "axes.titleweight": "bold", "axes.titlesize": 12, "font.size": 10, "legend.frameon": False,
    })


def save(fig, name: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / f"{name}.png")
