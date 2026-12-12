import random
from collections.abc import Iterator

FRASES_ESPERA: list[str] = [
    "Matangueando lo que estaba tirado por ahí...",
    "Buscándole dueño al video... no apareció nadie.",
    "Diciéndole que no a Venner...",
    "Sacándole el polvo a los bytes…",
    "Cebando un mate lavado mientras baja...",
    "Sobornando a un empleado de YouTube...",
    "Enviando el CV de mi creador a Accenture...",
    "Che, denle laburo a mi creador; no me deja en paz.",
    "Atendiendo a este bolud- Descargando para el usuario...",
    "Preparando el final de Progra II...",
    "Podrías estar estudiando mientras se descarga esto...",
    "No sé si la promocionás, eh...",
    "Accio video; Petrificus Totalus creador de contenido...",
    "Amigo, laburá un poquito vos también...",
    "Loco, AYUDAME...",
    "Pidiéndole a Malena que rece..."
]


def frases_aleatorias(frases: list[str] | None = None) -> Iterator[str]:
    base = list(FRASES_ESPERA if frases is None else frases)
    if not base:
        return
    ultima = None
    while True:
        tanda = base[:]
        random.shuffle(tanda)
        if len(tanda) > 1 and tanda[0] == ultima:
            tanda[0], tanda[-1] = tanda[-1], tanda[0]
        for frase in tanda:
            yield frase
        ultima = tanda[-1]
