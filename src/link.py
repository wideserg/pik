"""Small clickable URL labels."""

from __future__ import annotations

import tkinter as tk
import webbrowser


def link_label(
    parent: tk.Misc,
    text: str,
    url: str,
    *,
    bg: str,
    fg: str,
    font: tuple[str, int] | tuple[str, int, str],
) -> tk.Label:
    lbl = tk.Label(parent, text=text, bg=bg, fg=fg, font=font, cursor="hand2")

    def _open(_event: tk.Event | None = None) -> None:
        webbrowser.open(url)

    lbl.bind("<Button-1>", _open)
    return lbl
