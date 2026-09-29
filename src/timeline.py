"""Change timeline window — history of model/price diffs."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any

from prices import PriceChange, format_compact_prices, load_history
from theme import get_palette


TIMELINE_WIDTH = 460
TIMELINE_HEIGHT = 420
FONT_TITLE = ("Segoe UI", 12, "bold")
FONT_DATE = ("Segoe UI Semibold", 9)
FONT_BODY = ("Segoe UI", 9)
FONT_EMPTY = ("Segoe UI", 10)


def _format_at(iso: str) -> str:
    # "2026-09-29T13:15:22" → "2026-09-29 13:15"
    if "T" in iso:
        date_part, time_part = iso.split("T", 1)
        return f"{date_part} {time_part[:5]}"
    return iso


def _event_lines(event: dict[str, Any]) -> list[str]:
    lines: list[str] = []
    prices = event.get("prices") or {}
    for name in event.get("added") or []:
        model = prices.get(name)
        if model:
            lines.append(f"+ {name} — {format_compact_prices(model)}")
        else:
            lines.append(f"+ {name}")
    for name in event.get("removed") or []:
        lines.append(f"− {name}")
    for change in event.get("changed") or []:
        lines.append(
            PriceChange(
                name=str(change.get("name", "?")),
                field=str(change.get("field", "")),
                old=change.get("old"),
                new=change.get("new"),
            ).line()
        )
    return lines


class TimelineWindow:
    def __init__(self, root: tk.Tk, theme_name: str):
        self._root = root
        self._theme_name = theme_name
        self._win: tk.Toplevel | None = None

    @property
    def exists(self) -> bool:
        return self._win is not None and self._win.winfo_exists()

    def show(self) -> None:
        if self.exists:
            self._win.deiconify()
            self._win.lift()
            self._win.focus_force()
            return
        self._build()

    def destroy(self) -> None:
        if self._win is not None:
            try:
                self._win.destroy()
            except tk.TclError:
                pass
            self._win = None

    def _build(self) -> None:
        p = get_palette(self._theme_name)
        win = tk.Toplevel(self._root)
        self._win = win
        win.title("Pik — timeline")
        win.configure(bg=p["bg"])
        win.geometry(f"{TIMELINE_WIDTH}x{TIMELINE_HEIGHT}")
        win.minsize(360, 280)
        win.protocol("WM_DELETE_WINDOW", self.destroy)

        outer = tk.Frame(win, bg=p["bg"], padx=16, pady=12)
        outer.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            outer,
            text="Change timeline",
            bg=p["bg"],
            fg=p["accent"],
            font=FONT_TITLE,
            anchor="w",
        ).pack(anchor="w", pady=(0, 8))

        events = load_history()
        if not events:
            tk.Label(
                outer,
                text="No changes recorded yet.\nRefresh when Cursor updates models — they'll land here.",
                bg=p["bg"],
                fg=p["fg_muted"],
                font=FONT_EMPTY,
                justify=tk.LEFT,
                anchor="w",
            ).pack(anchor="w", pady=(20, 0))
            return

        canvas = tk.Canvas(outer, bg=p["bg"], highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(outer, orient=tk.VERTICAL, command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        content = tk.Frame(canvas, bg=p["bg"])
        window_id = canvas.create_window((0, 0), window=content, anchor="nw")

        def _on_frame_configure(_event: tk.Event | None = None) -> None:
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_configure(event: tk.Event) -> None:
            canvas.itemconfigure(window_id, width=event.width)

        content.bind("<Configure>", _on_frame_configure)
        canvas.bind("<Configure>", _on_canvas_configure)

        def _on_mousewheel(event: tk.Event) -> str | None:
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            return "break"

        def _bind_wheel(_event: tk.Event | None = None) -> None:
            canvas.bind_all("<MouseWheel>", _on_mousewheel)

        def _unbind_wheel(_event: tk.Event | None = None) -> None:
            canvas.unbind_all("<MouseWheel>")

        canvas.bind("<Enter>", _bind_wheel)
        canvas.bind("<Leave>", _unbind_wheel)
        win.bind("<Destroy>", lambda _e: _unbind_wheel(), add="+")

        # Newest first
        for event in reversed(events):
            block = tk.Frame(content, bg=p["panel_bg"])
            block.pack(fill=tk.X, pady=(0, 8))

            row = tk.Frame(block, bg=p["panel_bg"])
            row.pack(fill=tk.X)
            tk.Frame(row, bg=p["panel_accent"], width=3).pack(side=tk.LEFT, fill=tk.Y)

            inner = tk.Frame(row, bg=p["panel_bg"], padx=10, pady=8)
            inner.pack(side=tk.LEFT, fill=tk.X, expand=True)

            tk.Label(
                inner,
                text=_format_at(str(event.get("at", ""))),
                bg=p["panel_bg"],
                fg=p["fg_muted"],
                font=FONT_DATE,
                anchor="w",
            ).pack(anchor="w", pady=(0, 4))

            for line in _event_lines(event):
                tk.Label(
                    inner,
                    text=line,
                    bg=p["panel_bg"],
                    fg=p["fg_dim"],
                    font=FONT_BODY,
                    justify=tk.LEFT,
                    anchor="w",
                    wraplength=TIMELINE_WIDTH - 70,
                ).pack(anchor="w", pady=(0, 1))
