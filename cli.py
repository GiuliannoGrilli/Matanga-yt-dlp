"""Matanga: CLI con presentacion para descargar videos de YouTube.

"Matanga": lo que anda tirado por ay, sin dueño aparente, es de quien lo agarra.
Se ejecuta con el comando `matanga` (lanzador en ~/.local/bin/matanga).
"""
import argparse
import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yt_dlp  # noqa: E402
from descargador import descargar_video, obtener_formatos_video  # noqa: E402
from frases import frases_aleatorias  # noqa: E402

USE_COLOR = sys.stdout.isatty() and not os.environ.get("NO_COLOR")


def c(code: str) -> str:
    return f"\033[{code}m" if USE_COLOR else ""


R = c("0")
BOLD = c("1")
DIM = c("2")
RED = c("38;5;196")
YELLOW = c("38;5;220")
CYAN = c("38;5;45")

TITULO = [
    "███╗   ███╗ █████╗ ████████╗ █████╗ ███╗   ██╗ ██████╗  █████╗ ",
    "████╗ ████║██╔══██╗╚══██╔══╝██╔══██╗████╗  ██║██╔════╝ ██╔══██╗",
    "██╔████╔██║███████║   ██║   ███████║██╔██╗ ██║██║  ███╗███████║",
    "██║╚██╔╝██║██╔══██║   ██║   ██╔══██║██║╚██╗██║██║   ██║██╔══██║",
    "██║ ╚═╝ ██║██║  ██║   ██║   ██║  ██║██║ ╚████║╚██████╔╝██║  ██║",
    "╚═╝     ╚═╝╚═╝  ╚═╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚═╝  ╚═╝",
]


# --- Dibujo: pixel art renderizado con medios bloques (cada celda = 2 pixeles) ---
ANCHO, ALTO = 40, 24
BLANCO = (255, 255, 255)
CONTORNO = (45, 30, 40)


def _cubo256(rgb: tuple[int, int, int]) -> int:
    """Color RGB -> indice mas cercano de la paleta xterm de 256 colores."""
    r, g, b = rgb
    niveles = (0, 95, 135, 175, 215, 255)
    idx = [min(range(6), key=lambda i: abs(niveles[i] - v)) for v in rgb]
    cubo = 16 + 36 * idx[0] + 6 * idx[1] + idx[2]
    err_cubo = sum((niveles[i] - v) ** 2 for i, v in zip(idx, rgb))
    gris = min(range(24), key=lambda i: abs(8 + 10 * i - (r + g + b) / 3))
    err_gris = sum((8 + 10 * gris - v) ** 2 for v in rgb)
    return 232 + gris if err_gris < err_cubo else cubo


def dibujo() -> list[str]:
    """Un personaje de caricatura se lleva el logo de YouTube que estaba tirado."""
    lienzo: list[list] = [[None] * ANCHO for _ in range(ALTO)]

    def px(x: int, y: int, col) -> None:
        if 0 <= x < ANCHO and 0 <= y < ALTO:
            lienzo[y][x] = col

    def rect(x0: int, y0: int, x1: int, y1: int, col) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px(x, y, col)

    def elipse(cx: float, cy: float, rx: float, ry: float, col, solo=None) -> None:
        for y in range(ALTO):
            for x in range(ANCHO):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and (solo is None or solo(x, y)):
                    px(x, y, col)

    def linea(x0: float, y0: float, x1: float, y1: float, grosor: float, col) -> None:
        pasos = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(pasos + 1):
            t = i / pasos
            elipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, grosor / 2, grosor / 2, col)

    # ---- Logo de YouTube: rectangulo redondeado rojo + play blanco centrado ----
    lx0, ly0, lw, lh, radio = 17, 2, 21, 15, 4   # ancho/alto impares -> centro exacto
    for y in range(lh):
        for x in range(lw):
            dx = max(radio - x, x - (lw - 1 - radio), 0)
            dy = max(radio - y, y - (lh - 1 - radio), 0)
            if dx * dx + dy * dy <= radio * radio + 1:
                px(lx0 + x, ly0 + y, (255, 0, 0))
    cx, cy = lx0 + lw // 2, ly0 + lh // 2
    alto_play, largo_play = 9, 7                 # triangulo grande, caja centrada en (cx, cy)
    for d in range(-(alto_play // 2), alto_play // 2 + 1):
        ancho = max(1, round(largo_play * (1 - abs(d) / (alto_play / 2 + 0.5))))
        for k in range(ancho):
            px(cx - largo_play // 2 + k, cy + d, BLANCO)

    # ---- Personaje minimalista ----
    piel, buzo, pantalon, gorra = (255, 204, 153), (60, 185, 170), (55, 75, 150), (250, 190, 40)
    rect(6, 20, 7, 23, pantalon); rect(10, 20, 11, 23, pantalon)         # piernas
    rect(5, 23, 7, 23, BLANCO); rect(10, 23, 12, 23, BLANCO)             # zapatillas
    rect(4, 14, 12, 19, buzo)                                            # cuerpo
    linea(11, 15, 17, 12, 2, buzo)                                       # brazo agarrando el logo
    rect(16, 11, 17, 12, piel)                                           # mano
    elipse(8, 8, 4.5, 4.5, piel)                                         # cabeza
    elipse(8, 8, 4.5, 4.5, gorra, solo=lambda x, y: y <= 6)              # gorra
    rect(9, 6, 14, 6, gorra)                                             # visera hacia el logo
    rect(6, 8, 6, 9, CONTORNO); rect(10, 8, 10, 9, CONTORNO)             # ojos
    rect(7, 11, 9, 11, CONTORNO)                                         # sonrisa

    # ---- Render con medios bloques ----
    lineas = []
    for y in range(0, ALTO, 2):
        fila = ""
        for x in range(ANCHO):
            t, b = lienzo[y][x], lienzo[y + 1][x]
            if USE_COLOR:
                if t is None and b is None:
                    fila += " "
                elif b is None:
                    fila += f"\033[38;5;{_cubo256(t)}m▀\033[0m"
                elif t is None:
                    fila += f"\033[38;5;{_cubo256(b)}m▄\033[0m"
                else:
                    fila += f"\033[38;5;{_cubo256(t)};48;5;{_cubo256(b)}m▀\033[0m"
            else:  # sin color: lo blanco queda vacio (el play se ve como hueco)
                t = None if t == BLANCO else t
                b = None if b == BLANCO else b
                fila += " " if t is None and b is None else "▀" if b is None else "▄" if t is None else "█"
        lineas.append(fila.rstrip())

    lineas[ALTO // 4 - 2] += f"  {YELLOW}\"¡Esto estaba tirado! MATANGA, dijo la changa.\"{R}"
    return lineas


class Espera:
    """Muestra una frase de espera aleatoria con un spinner mientras dura la descarga.

    Es un context manager. Mientras está activo, redirige stdout/stderr por una
    salida que borra y vuelve a dibujar el spinner, así los mensajes normales
    (errores, avisos) no se pisan con la animación. Sin terminal interactiva
    (por ejemplo en una pipe) imprime una sola frase y no anima nada.
    """

    CUADROS = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
    CADA_FRASE = 4.0  # segundos entre frase y frase

    def __init__(self) -> None:
        self._frases = frases_aleatorias()
        self._frase = next(self._frases, "")
        self._cuadro = 0
        self._visible = False
        self._lock = threading.RLock()
        self._parar = threading.Event()
        self._hilo: threading.Thread | None = None
        self._out = sys.stdout
        self._err = sys.stderr
        self._animar = USE_COLOR and sys.stdout.isatty()

    # -- dibujo --
    def _linea(self) -> str:
        return f"  {CYAN}{self.CUADROS[self._cuadro]}{R} {DIM}{self._frase}{R}"

    def _borrar(self) -> None:
        if self._visible:
            self._out.write("\r\033[2K")
            self._visible = False

    def _dibujar(self) -> None:
        self._out.write(self._linea())
        self._out.flush()
        self._visible = True

    def _escribir(self, destino, texto: str) -> int:
        with self._lock:
            self._borrar()
            destino.write(texto)
            destino.flush()
            if not self._parar.is_set() and texto.endswith("\n"):
                self._dibujar()
        return len(texto)

    def _bucle(self) -> None:
        proxima = time.monotonic() + self.CADA_FRASE
        while not self._parar.wait(0.09):
            with self._lock:
                if time.monotonic() >= proxima:
                    self._frase = next(self._frases, self._frase)
                    proxima = time.monotonic() + self.CADA_FRASE
                self._cuadro = (self._cuadro + 1) % len(self.CUADROS)
                self._borrar()
                self._dibujar()

    # -- context manager --
    def __enter__(self) -> "Espera":
        if not self._animar:
            if self._frase:
                print(f"  {self._frase}")
            return self
        salida, errores = _Salida(self, self._out), _Salida(self, self._err)
        sys.stdout, sys.stderr = salida, errores  # type: ignore[assignment]
        with self._lock:
            self._dibujar()
        self._hilo = threading.Thread(target=self._bucle, daemon=True)
        self._hilo.start()
        return self

    def __exit__(self, *_exc) -> None:
        if self._hilo is None:
            return
        self._parar.set()
        self._hilo.join()
        with self._lock:
            self._borrar()
            self._out.flush()
        sys.stdout, sys.stderr = self._out, self._err


class _Salida:
    """Archivo falso que escribe a través de Espera para no pisar el spinner."""

    def __init__(self, espera: Espera, destino) -> None:
        self._espera, self._destino = espera, destino

    def write(self, texto: str) -> int:
        return self._espera._escribir(self._destino, texto)

    def flush(self) -> None:
        self._destino.flush()

    def isatty(self) -> bool:
        return self._destino.isatty()

    def __getattr__(self, nombre):
        return getattr(self._destino, nombre)


def mostrar_banner() -> None:
    print()
    for linea in TITULO:
        print(f"  {RED}{BOLD}{linea}{R}")
    print()
    for linea in dibujo():
        print(linea)
    print()
    print(f"  {BOLD}El perro... el perro pierde el... la maña pero no el coso, eh.{R}")
    print(f"  {DIM}Descargador de YouTube · yt-dlp {yt_dlp.version.__version__} · guarda en el Escritorio{R}")
    print()
    print(f"  {CYAN}Uso rápido:{R} matanga {DIM}<link> [resolución] [--inicio 0:45 --fin 1:39]{R}")
    print(f"  {DIM}Sin argumentos te pregunto todo. Ctrl+C para salir.{R}")
    print()


def preguntar(texto: str, defecto: str = "") -> str:
    sufijo = f" {DIM}[{defecto}]{R}" if defecto else ""
    respuesta = input(f"  {YELLOW}?{R} {texto}{sufijo}: ").strip()
    return respuesta or defecto


def modo_interactivo() -> None:
    url = preguntar("Pegá el link de YouTube")
    if not url:
        print(f"  {DIM}Sin link no hay MATANGA. A kasa, pt.{R}")
        return

    print(f"  {DIM}Buscando resoluciones disponibles...{R}")
    disponibles = obtener_formatos_video(url)
    if disponibles:
        defecto = max((h for h in disponibles if h <= 1080), default=disponibles[-1])
        print(f"  Disponibles: {', '.join(f'{h}p' for h in disponibles)}")
    else:
        defecto = 1080
    texto = preguntar("Resolución", str(defecto)).lower().rstrip("p")
    try:
        resolucion = int(texto)
    except ValueError:
        print(f"  {DIM}No entendí '{texto}', uso {defecto}p.{R}")
        resolucion = defecto

    inicio = fin = None
    if preguntar("¿Recortar un fragmento? s/N", "n").lower().startswith("s"):
        inicio = preguntar("Inicio (ej. 0:45)") or None
        fin = preguntar("Fin (ej. 1:39)") or None

    print()
    with Espera():
        descargar_video(url, resolucion, inicio, fin, silencioso=True)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="matanga",
        description="Descargador de videos de YouTube. Sin argumentos, modo interactivo.",
    )
    parser.add_argument("url", nargs="?", help="El link del video de YouTube")
    parser.add_argument("resolucion", type=int, nargs="?", default=1080,
                        help="La resolución deseada (ej. 480, 720, 1080)")
    parser.add_argument("--inicio", default=None, help="Tiempo de inicio (ej. 0:45)")
    parser.add_argument("--fin", default=None, help="Tiempo de fin (ej. 1:39)")
    parser.add_argument("--audio", action="store_true", help="Descargar solo el audio en MP3")

    if any(a in ("-h", "--help") for a in sys.argv[1:]):
        mostrar_banner()
    args = parser.parse_args()

    mostrar_banner()
    try:
        if args.url:
            with Espera():
                descargar_video(args.url, args.resolucion, args.inicio, args.fin, args.audio,
                                silencioso=True)
        else:
            modo_interactivo()
    except (KeyboardInterrupt, EOFError):
        print(f"\n  {DIM}Cancelado. ¡Chau!{R}")
        sys.exit(130)


if __name__ == "__main__":
    main()
