"""Terminal lyric animation for Raim Laode - Dunia Yang Nanti."""

from __future__ import annotations

import os
import random
import sys
import textwrap
import time
import unicodedata
from dataclasses import dataclass
from typing import Iterable


QUOTE_TEXT = (
    "Cinta akan datang pada waktunya, tapi ketangguhan tidak bisa ditunda. "
    "Jadi sebelum sibuk mencari siapa yang mau menemanimu, pastikan Anda sudah tahu siapa dirimu. "
    "Karena cinta yang datang kepada seseorang yang belum selesai dengan dirinya sendiri "
    "bukanlah hadiah, melainkan ujian yang bisa mematahkan dua hati sekaligus."
)

LYRICS = [
    ("Dunia Yang Nanti - Raim Laode", 3.0),
    ("Itulah kenapa jatuh cinta dikatakan jatuh", 9.0),
    ("Karena sebagaimana kita jatuh", 4.0),
    ("kita tidak punya kuasa", 4.0),
    ("Pilih jatuh pada hati yang mana", 6.0),
]

FLAKES = ("⋆", "꙳", "•", "❅", "‧", "❆", "₊")
TITLE_LINES = (
    "⋆꙳•❅*‧ ‧*❆ ₊⋆",
    "Before Love",
    "Dunia Yang Nanti",
    "⋆꙳•❅*‧ ‧*❆ ₊⋆",
)
CLOSING_LINES = ("selesaikan dirimu dulu.",)
SONG_LABEL = "── Dunia Yang Nanti ──"

DEFAULT_WIDTH = 70
DEFAULT_HEIGHT = 22
MIN_WIDTH = 46
MIN_HEIGHT = 18
FPS = 0.04
SNOW_FALL_CHANCE = 0.09
SNOW_CLEAR_CHANCE = 0.10
SNOW_SPAWN_CHANCE = 0.01
INTRO_SECONDS = 3.0
QUOTE_SECONDS = 4.0
CLOSING_SECONDS = 3.5


@dataclass(frozen=True)
class CanvasSize:
    width: int
    height: int


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def hide_cursor() -> None:
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()


def show_cursor() -> None:
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()


def visual_length(text: str) -> int:
    return sum(2 if is_wide_char(char) else 1 for char in text)


def is_wide_char(char: str) -> bool:
    return unicodedata.east_asian_width(char) in {"W", "F"}


def get_canvas_size() -> CanvasSize:
    """Return canvas size that fits small terminals without forcing resize."""
    try:
        terminal = os.get_terminal_size()
    except OSError:
        return CanvasSize(DEFAULT_WIDTH, DEFAULT_HEIGHT)

    width = max(MIN_WIDTH, min(DEFAULT_WIDTH, terminal.columns - 2))
    height = max(MIN_HEIGHT, min(DEFAULT_HEIGHT, terminal.lines - 2))
    return CanvasSize(width, height)


def get_vertical_padding(height: int) -> int:
    try:
        terminal_height = os.get_terminal_size().lines
    except OSError:
        return 0

    return max(0, (terminal_height - height) // 2)


def wrap_text(text: str, width: int) -> list[str]:
    return textwrap.wrap(text, width=max(28, width - 8))


def fit_text(text: str, width: int) -> str:
    max_width = max(10, width - 4)
    if visual_length(text) <= max_width:
        return text

    return f"{text[: max_width - 3].rstrip()}..."


def new_frame(width: int, height: int) -> list[list[str]]:
    return [[" "] * width for _ in range(height)]


def write_centered(frame: list[list[str]], text: str, row: int, width: int) -> None:
    if not 0 <= row < len(frame):
        return

    text = fit_text(text, width)
    column = (width - visual_length(text)) // 2

    for char in text:
        char_width = 2 if is_wide_char(char) else 1
        if 0 <= column < width and column + char_width <= width:
            frame[row][column] = char
            if char_width == 2:
                frame[row][column + 1] = ""
        column += char_width


def write_lines_centered(
    frame: list[list[str]],
    lines: Iterable[str],
    start_row: int,
    width: int,
) -> None:
    for offset, line in enumerate(lines):
        row = start_row + offset
        if 0 <= row < len(frame):
            frame[row] = [" "] * width
            write_centered(frame, line, row, width)


def frame_to_text(frame: list[list[str]]) -> str:
    return "\n".join("".join(row) for row in frame)


def update_snow(snow: list[list[str]], width: int, height: int) -> None:
    for row in range(height - 1, 0, -1):
        for column in range(width):
            if snow[row - 1][column] != " " and random.random() < SNOW_FALL_CHANCE:
                snow[row][column] = snow[row - 1][column]
                snow[row - 1][column] = " "

    for column in range(width):
        if random.random() < SNOW_CLEAR_CHANCE:
            snow[height - 1][column] = " "

    for column in range(width):
        if snow[0][column] == " " and random.random() < SNOW_SPAWN_CHANCE:
            snow[0][column] = random.choice(FLAKES)


def render_snow_scene(
    snow: list[list[str]],
    lyric: str,
    quote_lines: Iterable[str],
    size: CanvasSize,
) -> str:
    update_snow(snow, size.width, size.height)
    frame = [row[:] for row in snow]

    quote_start = max(2, (size.height - len(list(quote_lines))) // 2 - 2)
    write_lines_centered(frame, quote_lines, quote_start, size.width)

    lyric_row = size.height - 4
    write_lines_centered(
        frame,
        (SONG_LABEL, lyric, ""),
        lyric_row - 1,
        size.width,
    )

    return frame_to_text(frame)


def render_static_scene(
    lines: Iterable[str],
    size: CanvasSize,
    row_offset: int = 0,
) -> str:
    lines = tuple(lines)
    frame = new_frame(size.width, size.height)
    start_row = (size.height - len(lines)) // 2 + row_offset
    write_lines_centered(frame, lines, start_row, size.width)
    return frame_to_text(frame)


def write_scene(scene: str, padding: int) -> None:
    sys.stdout.write("\033[H" + "\n" * padding + scene)
    sys.stdout.flush()


def animate_for(seconds: float, render_frame, padding: int) -> None:
    deadline = time.time() + seconds
    while time.time() < deadline:
        write_scene(render_frame(), padding)
        time.sleep(FPS)


def main() -> None:
    size = get_canvas_size()
    padding = get_vertical_padding(size.height)
    quote_lines = tuple(wrap_text(QUOTE_TEXT, size.width))
    snow = new_frame(size.width, size.height)

    try:
        hide_cursor()
        clear_screen()

        write_scene(render_static_scene(TITLE_LINES, size, row_offset=-1), padding)
        time.sleep(INTRO_SECONDS)

        animate_for(
            QUOTE_SECONDS,
            lambda: render_snow_scene(snow, "", quote_lines, size),
            padding,
        )

        for lyric, duration in LYRICS:
            animate_for(
                duration,
                lambda line=lyric: render_snow_scene(snow, line, quote_lines, size),
                padding,
            )

        clear_screen()
        write_scene(render_static_scene(CLOSING_LINES, size), padding)
        time.sleep(CLOSING_SECONDS)
        clear_screen()
    except KeyboardInterrupt:
        clear_screen()
    finally:
        show_cursor()


if __name__ == "__main__":
    main()
