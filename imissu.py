import os
import sys
import time
import random
import unicodedata
import textwrap

# Quote utama di tengah layar
QUOTE_TEXT = (
    "Cinta akan datang pada waktunya, tapi ketangguhan tidak bisa ditunda. "
    "Jadi sebelum sibuk mencari siapa yang mau menemanimu, pastikan Anda sudah tahu siapa dirimu. "
    "Karena cinta yang datang kepada seseorang yang belum selesai dengan dirinya sendiri "
    "bukanlah hadiah, melainkan ujian yang bisa mematahkan dua hati sekaligus."
)

# Isi lirik Raim Laode - Dunia Yang Nanti di sini.
# Format: ("teks lirik", durasi_detik)
LYRICS = [
    ("Dunia Yang Nanti - Raim Laode", 3),
    ("Itulah kenapa jatuh cinta dikatakan jatuh", 9),
    ("Karena sebagaimana kita jatuh", 4),
    ("kita tidak punya kuasa", 4),
    ("Pilih jatuh pada hati yang mana", 6),
]

# Set karakter Unicode estetik pilihanmu
FLAKES = ["⋆", "꙳", "•", "❅", "‧", "❆", "₊"]
WIDTH = 70
HEIGHT = 22
FPS = 0.04

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def hide_cursor():
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()

def show_cursor():
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()

def get_padding(height=HEIGHT):
    try:
        term_height = os.get_terminal_size().lines
        return max(0, (term_height - height) // 2)
    except OSError:
        return 0

def get_canvas_size():
    """Ambil ukuran terminal VS Code tanpa memaksa user memperbesar terminal."""
    try:
        size = os.get_terminal_size()
        width = max(46, min(WIDTH, size.columns - 2))
        height = max(18, min(HEIGHT, size.lines - 2))
        return width, height
    except OSError:
        return WIDTH, HEIGHT

def get_visual_length(text):
    """Menghitung panjang visual teks, memperhitungkan karakter double-width"""
    length = 0
    for char in text:
        if unicodedata.east_asian_width(char) in ('W', 'F'):
            length += 2
        else:
            length += 1
    return length

def wrap_quote(text, width):
    """Bungkus quote agar muat terminal kecil."""
    return textwrap.wrap(text, width=max(28, width - 8))

def fit_text(text, width):
    """Potong teks panjang agar tetap rapi di terminal kecil."""
    max_width = max(10, width - 4)
    if get_visual_length(text) <= max_width:
        return text
    return text[:max_width - 3].rstrip() + "..."

def put_centered_text(frame, text, row, width, height):
    """Menempel teks tepat di tengah berdasarkan panjang visual."""
    text = fit_text(text, width)
    visual_len = get_visual_length(text)
    col = (width - visual_len) // 2

    for ch in text:
        char_len = 2 if unicodedata.east_asian_width(ch) in ('W', 'F') else 1
        if 0 <= row < height and 0 <= col < width and col + char_len <= width:
            frame[row][col] = ch
            if char_len == 2:
                frame[row][col + 1] = ""
        col += char_len

def render(lyric: str, snow: list[list[str]], quote_lines=None, width=WIDTH, height=HEIGHT) -> str:
    """Render partikel, quote di tengah, dan lirik di bawah."""
    
    # Geser salju ke bawah (logic dari bawah ke atas)
    for r in range(height - 1, 0, -1):
        for c in range(width):
            if snow[r - 1][c] != " ":
                # Kecepatan sedang
                if random.random() < 0.09:
                    snow[r][c] = snow[r - 1][c]
                    snow[r - 1][c] = " "

    # Bersihkan baris paling bawah secara berkala
    for c in range(width):
        if random.random() < 0.10:
            snow[height - 1][c] = " "

    # Spawn salju baru di baris paling atas
    for c in range(width):
        if snow[0][c] == " ":
            # PERBAIKAN: Peluang diturunkan ke 0.015 agar salju lebih sedikit & bersih
            snow[0][c] = random.choice(FLAKES) if random.random() < 0.010 else " "
    
    # Duplikat frame untuk rendering teks tanpa merusak array utama salju
    frame = [row[:] for row in snow]
    if quote_lines:
        quote_start = max(2, (height - len(quote_lines)) // 2 - 2)
        for i, line in enumerate(quote_lines):
            row = quote_start + i
            if 0 <= row < height:
                frame[row] = [" "] * width
                put_centered_text(frame, line, row, width, height)

    lyric_row = height - 4
    for row in [lyric_row - 1, lyric_row, lyric_row + 1]:
        if 0 <= row < height:
            frame[row] = [" "] * width

    put_centered_text(frame, "── Dunia Yang Nanti ──", lyric_row - 1, width, height)
    put_centered_text(frame, lyric, lyric_row, width, height)
            
    return "\n".join("".join(row) for row in frame)

def render_simple_text(lines, pad_rows=0, width=WIDTH, height=HEIGHT):
    """Fungsi pembantu untuk menampilkan teks diam (judul/closing) di tengah layar bersih"""
    total_text_rows = len(lines)
    start_row = (height - total_text_rows) // 2 + pad_rows
    
    # Membuat canvas kosong
    frame = [[" "] * width for _ in range(height)]
    
    # Menempel teks baris per baris
    for i, text in enumerate(lines):
        r = start_row + i
        if 0 <= r < height:
            visual_len = get_visual_length(text)
            c = (width - visual_len) // 2
            
            curr_c = c
            for ch in text:
                char_len = 2 if unicodedata.east_asian_width(ch) in ('W', 'F') else 1
                if 0 <= curr_c < width and curr_c + char_len <= width:
                    frame[r][curr_c] = ch
                    if char_len == 2:
                        frame[r][curr_c+1] = ""
                    curr_c += char_len
                else:
                    curr_c += char_len

    return "\n".join("".join(row) for row in frame)

def main():
    width, height = get_canvas_size()
    quote_lines = wrap_quote(QUOTE_TEXT, width)

    # Diinisialisasi kosong total agar salju turun bertahap
    snow = [[" "] * width for _ in range(height)]
    pad = get_padding(height)
    
    try:
        hide_cursor()
        clear()
        

        title_lines = [
            "⋆꙳•❅*‧ ‧*❆ ₊⋆",
            "Before Love",
            "Dunia Yang Nanti",
            "⋆꙳•❅*‧ ‧*❆ ₊⋆"
        ]
        
        title_output = render_simple_text(title_lines, pad_rows=-1, width=width, height=height)
        sys.stdout.write("\033[H" + "\n" * pad + title_output)
        sys.stdout.flush()
        time.sleep(3.0)
        

        deadline = time.time() + 4.0
        while time.time() < deadline:
            sys.stdout.write("\033[H" + "\n" * pad + render("", snow, quote_lines, width, height))
            sys.stdout.flush()
            time.sleep(FPS)
            

        for lyric, duration in LYRICS:
            deadline = time.time() + duration
            while time.time() < deadline:
                sys.stdout.write("\033[H" + "\n" * pad + render(lyric, snow, quote_lines, width, height))
                sys.stdout.flush()
                time.sleep(FPS)
                

        clear()
        closing_lines = ["selesaikan dirimu dulu."]
        closing_output = render_simple_text(closing_lines, width=width, height=height)
        sys.stdout.write("\033[H" + "\n" * pad + closing_output)
        sys.stdout.flush()
        time.sleep(3.5)
        clear()

    except KeyboardInterrupt:
        clear()
    finally:
        show_cursor()

if __name__ == "__main__":
    main()
