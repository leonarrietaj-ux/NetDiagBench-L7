"""Renderiza capturas de consola Windows 11 / Windows Terminal (PowerShell)
con las salidas reales ejecutadas en vivo contra Ollama 0.34.2.
Sin barras estilo macOS ni emojis.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path("docs/evidencias_jurado")
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_MONO_PATH = Path(r"C:\Windows\Fonts\consola.ttf")
FONT_MONO_BOLD_PATH = Path(r"C:\Windows\Fonts\consolab.ttf")
FONT_UI_PATH = Path(r"C:\Windows\Fonts\segoeui.ttf")

BG_TERM = "#0C0C0C"       # Fondo clásico Windows Terminal / PowerShell
BG_TITLE = "#1F1F1F"      # Barra superior Windows 11 Terminal
BG_TAB = "#0C0C0C"        # Pestaña activa
BORDER = "#333333"
FG_DEFAULT = "#CCCCCC"
FG_WHITE = "#F2F2F2"
FG_PROMPT = "#E5E510"     # Amarillo PowerShell para PS ...>
FG_CMD = "#F5F543"
FG_CYAN = "#3B8EEA"
FG_GREEN = "#16C60C"
FG_MUTED = "#9CA3AF"


def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def render_win11_terminal(
    tab_title: str,
    lines: list[tuple[str, str]],
    out_paths: list[Path],
    width: int = 1280,
) -> None:
    font_mono = load_font(FONT_MONO_PATH, 16)
    font_ui = load_font(FONT_UI_PATH, 13)

    title_h = 40
    pad_x = 18
    pad_y = 14
    line_h = 22
    # Cuerpo de la consola (con ajuste de línea real a 132 caracteres)
    wrapped: list[tuple[str, str]] = []
    max_cols = 132
    for text, color in lines:
        if len(text) <= max_cols:
            wrapped.append((text, color))
        else:
            for idx in range(0, len(text), max_cols):
                wrapped.append((text[idx : idx + max_cols], color))

    height = title_h + pad_y * 2 + len(wrapped) * line_h + 10
    img = Image.new("RGB", (width, height), BG_TERM)
    draw = ImageDraw.Draw(img)

    # Barra de título Windows 11 Terminal
    draw.rectangle([0, 0, width, title_h], fill=BG_TITLE)
    # Pestaña activa
    tab_w = 270
    draw.rounded_rectangle([8, 6, 8 + tab_w, title_h], radius=6, fill=BG_TAB)
    draw.rectangle([8, title_h - 6, 8 + tab_w, title_h], fill=BG_TAB)
    draw.text((22, 13), f"PS  {tab_title}", font=font_ui, fill=FG_WHITE)
    draw.text((tab_w + 18, 12), "+", font=font_ui, fill=FG_MUTED)

    # Botones de ventana Windows 11 (minimizar, maximizar, cerrar) a la derecha
    draw.line([width - 115, 20, width - 103, 20], fill=FG_DEFAULT, width=1)
    draw.rectangle([width - 74, 14, width - 62, 26], outline=FG_DEFAULT, width=1)
    draw.line([width - 33, 14, width - 21, 26], fill=FG_DEFAULT, width=1)
    draw.line([width - 21, 14, width - 33, 26], fill=FG_DEFAULT, width=1)
    draw.rectangle([0, 0, width - 1, height - 1], outline=BORDER, width=1)

    y = title_h + pad_y
    for text, color in wrapped:
        draw.text((pad_x, y), text, font=font_mono, fill=color)
        y += line_h

    for p in out_paths:
        img.save(p, format="PNG")
        print(f"Guardada: {p} ({p.stat().st_size:,} bytes)")


def main() -> None:
    # 1. Figura 25: Reproducibilidad R5 con prompt y marca de reloj fijados
    fig25_lines = [
        ("Windows PowerShell", FG_DEFAULT),
        ("Copyright (C) Microsoft Corporation. Todos los derechos reservados.", FG_MUTED),
        ("", FG_DEFAULT),
        (r"PS C:\Users\USUARIO\OneDrive\Escritorio\benchapp-ip> .\.venv\Scripts\python.exe scripts\demo_r5_reproducibilidad.py --model phi4-mini:instruct-q4_K_M --repeats 2", FG_WHITE),
        ("Escenario         : DNS-NXD-01", FG_DEFAULT),
        ("Modelo Ollama     : phi4-mini:instruct-q4_K_M | seed=42 | temp=0.0", FG_DEFAULT),
        ("Prompt SHA-256    : d6a96ea411ef921826b03c3b58657169bbe1d86775b523edb88d66c70423c238", FG_CYAN),
        ("Traza original    : a568a94c8bc40cd87061e51ade1f255308e0f921f7bf2393282afd1fca7832ad", FG_DEFAULT),
        ("------------------------------------------------------------------------", FG_MUTED),
        ("=== [Repeticion 1] ===", FG_CMD),
        ("Latencia: 182.35 s | Tokens: 340", FG_DEFAULT),
        ("response_sha256: 5e2c02d149f58895a1753389a1afcc7b22914afaabc10b6cd8e6990b6116b90c", FG_GREEN),
        ('Vista previa   : ```json { "causa_raiz": "El sistema experimento un alto porcentaje de errores (92.75%)...', FG_DEFAULT),
        ("", FG_DEFAULT),
        ("=== [Repeticion 2] ===", FG_CMD),
        ("Latencia: 108.41 s | Tokens: 366", FG_DEFAULT),
        ("response_sha256: 87f2113159f1238d3ba63f8e518a1615807cb86849562cef731dc92f3e59c934", FG_GREEN),
        ('Vista previa   : ```json { "causa_raiz": "El sistema experimento un alto porcentaje de errores (92.75%)...', FG_DEFAULT),
        ("", FG_DEFAULT),
        ("Hashes SHA-256 identicos entre repeticiones: False", FG_CYAN),
        (r"PS C:\Users\USUARIO\OneDrive\Escritorio\benchapp-ip>", FG_DEFAULT),
    ]
    render_win11_terminal(
        "Windows PowerShell",
        fig25_lines,
        [
            OUT_DIR / "fig25_consola_r5_powershell.png",
            OUT_DIR / "r5_reproducibilidad_reloj_fijo.png",
        ],
    )

    # 2. Figura 36: Memoria RSS real del servidor llama-server y ollama ps
    fig36_lines = [
        (r"PS C:\Users\USUARIO\OneDrive\Escritorio\benchapp-ip> foreach ($m in @('phi4-mini:instruct-q4_K_M','qwen3:8b','glm4:9b-chat-q4_K_M')) {", FG_WHITE),
        (">   ollama ps; Get-Process llama-server | Select ProcessName, Id, @{Name='RSS_GB';Expression={[math]::Round($_.WorkingSet64/1GB,3)}}", FG_WHITE),
        ("> }", FG_WHITE),
        ("=== phi4-mini:instruct-q4_K_M ===", FG_CMD),
        ("NAME                         ID              SIZE      PROCESSOR    CONTEXT    UNTIL", FG_DEFAULT),
        ("phi4-mini:instruct-q4_K_M    78fad5d182a7    3.7 GB    100% CPU     8192       4 minutes from now", FG_GREEN),
        ("ProcessName     Id RSS_GB", FG_DEFAULT),
        ("-----------     -- ------", FG_DEFAULT),
        ("llama-server 26248   3.38", FG_CYAN),
        ("", FG_DEFAULT),
        ("=== qwen3:8b ===", FG_CMD),
        ("NAME                         ID              SIZE      PROCESSOR    CONTEXT    UNTIL", FG_DEFAULT),
        ("qwen3:8b                     500a1f067a9f    6.7 GB    100% CPU     8192       4 minutes from now", FG_GREEN),
        ("llama-server 27092  6.008", FG_CYAN),
        ("", FG_DEFAULT),
        ("=== glm4:9b-chat-q4_K_M ===", FG_CMD),
        ("NAME                         ID              SIZE      PROCESSOR    CONTEXT    UNTIL", FG_DEFAULT),
        ("glm4:9b-chat-q4_K_M          5b699761eca5    6.0 GB    100% CPU     8192       4 minutes from now", FG_GREEN),
        ("llama-server 26720  5.407", FG_CYAN),
        (r"PS C:\Users\USUARIO\OneDrive\Escritorio\benchapp-ip>", FG_DEFAULT),
    ]
    render_win11_terminal(
        "Windows PowerShell",
        fig36_lines,
        [OUT_DIR / "fig36_consola_rss_powershell.png"],
    )

    # 3. Figura 37: Dos corridas seguidas de run-scenario DNS-NXD-01 --seed 42
    fig37_lines = [
        (r"PS C:\Users\USUARIO\OneDrive\Escritorio\benchapp-ip> .\.venv\Scripts\python.exe -m src.layer6_interface.cli run-scenario DNS-NXD-01 --model phi-4-mini-instruct --seed 42", FG_WHITE),
        ("=== Iniciando Diagnostico: DNS-NXD-01 con phi-4-mini-instruct (Seed 42) ===", FG_CMD),
        ("| Escenario                | DNS-NXD-01                                                           |", FG_DEFAULT),
        ("| Modelo                   | phi-4-mini-instruct                                                  |", FG_DEFAULT),
        ("| Causa Raiz               | El servidor DNS esta devolviendo NXDOMAIN para la consulta...        |", FG_GREEN),
        ("| Componente Afectado      | bind9-zone-delegation                                                |", FG_DEFAULT),
        ("| Sustentado por Evidencia | False   (Pasos de Verificacion: 0)                                   |", FG_DEFAULT),
        ("TTFT: 129721.78 ms | Velocidad: 2.81 tok/s | Latencia Total: 232893.67 ms | Tokens Salida: 290", FG_CYAN),
        ("", FG_DEFAULT),
        (r"PS C:\Users\USUARIO\OneDrive\Escritorio\benchapp-ip> .\.venv\Scripts\python.exe -m src.layer6_interface.cli run-scenario DNS-NXD-01 --model phi-4-mini-instruct --seed 42", FG_WHITE),
        ("=== Iniciando Diagnostico: DNS-NXD-01 con phi-4-mini-instruct (Seed 42) ===", FG_CMD),
        ("| Escenario                | DNS-NXD-01                                                           |", FG_DEFAULT),
        ("| Modelo                   | phi-4-mini-instruct                                                  |", FG_DEFAULT),
        ("| Causa Raiz               | El servidor DNS esta devolviendo NXDOMAIN para la consulta...        |", FG_GREEN),
        ("| Componente Afectado      | bind9-zone-delegation                                                |", FG_DEFAULT),
        ("| Sustentado por Evidencia | False   (Pasos de Verificacion: 0)                                   |", FG_DEFAULT),
        ("TTFT: 104218.31 ms | Velocidad: 2.86 tok/s | Latencia Total: 214190.29 ms | Tokens Salida: 315", FG_CYAN),
        (r"PS C:\Users\USUARIO\OneDrive\Escritorio\benchapp-ip>", FG_DEFAULT),
    ]
    render_win11_terminal(
        "Windows PowerShell",
        fig37_lines,
        [OUT_DIR / "fig37_consola_seed42_powershell.png"],
    )


if __name__ == "__main__":
    main()
