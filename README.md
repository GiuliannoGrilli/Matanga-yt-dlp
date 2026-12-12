<div align="center">

```
███╗   ███╗ █████╗ ████████╗ █████╗ ███╗   ██╗ ██████╗  █████╗
████╗ ████║██╔══██╗╚══██╔══╝██╔══██╗████╗  ██║██╔════╝ ██╔══██╗
██╔████╔██║███████║   ██║   ███████║██╔██╗ ██║██║  ███╗███████║
██║╚██╔╝██║██╔══██║   ██║   ██╔══██║██║╚██╗██║██║   ██║██╔══██║
██║ ╚═╝ ██║██║  ██║   ██║   ██║  ██║██║ ╚████║╚██████╔╝██║  ██║
╚═╝     ╚═╝╚═╝  ╚═╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚═╝  ╚═╝
```

### Lo que anda tirado por ahí, es de quien lo agarra.

Descargador de YouTube para macOS: una CLI con personalidad y una app de escritorio, ambas sobre **yt-dlp**.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/macOS-000000?style=flat-square&logo=apple&logoColor=white)
![yt-dlp](https://img.shields.io/badge/powered%20by-yt--dlp-FF0000?style=flat-square&logo=youtube&logoColor=white)
![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41CD52?style=flat-square&logo=qt&logoColor=white)

</div>

---

## Características

- **Video hasta 4K**: elegís la resolución y Matanga baja la mejor disponible que no la supere (por ejemplo, si pedís 1080p y el video llega a 720p, baja 720p).
- **"Solo audio" en MP3** a 192 kbps, en caso de que no quieras el video.
- **Recorte de fragmentos**: descargá sólo un tramo (`--inicio 0:45 --fin 1:39`) sin bajar el video entero.
- **Modo interactivo**: escribís `matanga` y te va preguntando todo, con las resoluciones reales disponibles del video.
- **Modo directo**: pasás todo por argumentos, ideal para scripts y alias.
- **Notificaciones nativas de macOS** al empezar, terminar o fallar una descarga.
- **Quita la cuarentena** (`xattr -c`) del archivo descargado para que abra sin avisos.
- **App de escritorio (SpotDark)** con interfaz oscura hecha en PyQt6.

## Requisitos

| Requisito | Para qué |
| --- | --- |
| macOS (Windows fácilmente implementable) | Notificaciones y empaquetado de la app |
| Python 3.13 | Entorno de ejecución |
| [`ffmpeg`](https://ffmpeg.org) | Unir video y audio, extraer MP3 y recortar |
| Firefox con sesión iniciada en YouTube | Matanga lee las cookies de Firefox para evitar bloqueos y límites de calidad |

```bash
brew install ffmpeg
```

## Instalación

```bash
git clone https://github.com/GiuliannoGrilli/Matanga-yt-dlp.git ~/Matanga
cd ~/Matanga
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### El comando `matanga`

Para llamarlo desde cualquier carpeta, creá un lanzador en un directorio que ya esté en tu `PATH` (por ejemplo `~/.local/bin`):

```bash
mkdir -p ~/.local/bin
cat > ~/.local/bin/matanga <<'EOF'
#!/bin/zsh
exec "$HOME/Matanga/.venv/bin/python" "$HOME/Matanga/cli.py" "$@"
EOF
chmod +x ~/.local/bin/matanga
```

Si movés el proyecto a otra carpeta, actualizá las rutas del lanzador. Para quitar el comando, borrá ese archivo.

## Uso

### Modo interactivo

```bash
matanga
```

Muestra el banner y te pregunta el link, la resolución (con las disponibles para ese video) y si querés recortar un fragmento. Para bajar solo el audio, mirá la sección [Solo audio (MP3)](#solo-audio-mp3).

### Modo directo

```bash
matanga <"link entre comillas">  [resolución] [--audio] [--inicio 0:45 --fin 1:39]
```

| Argumento | Descripción | Por defecto |
| --- | --- | --- |
| `link` | URL del video de YouTube | — |
| `resolución` | La deseada: `480`, `720`, `1080`, `1440`, `2160` | `1080` |
| `--audio` | Descargar solo el audio en MP3 | desactivado |
| `--inicio` | Inicio del fragmento (`mm:ss` o `hh:mm:ss`) | — |
| `--fin` | Fin del fragmento (`mm:ss` o `hh:mm:ss`) | — |

**Ejemplos**

```bash
matanga https://youtu.be/XXXXXXXXXXX                      # 1080p, o la mejor menor disponible
matanga https://youtu.be/XXXXXXXXXXX 2160                 # hasta 4K
matanga https://youtu.be/XXXXXXXXXXX --audio              # MP3
matanga https://youtu.be/XXXXXXXXXXX 720 --inicio 0:45 --fin 1:39
```

Los archivos se guardan en el **Escritorio**. El nombre del video incluye la resolución real descargada, por ejemplo `Titulo_1080p.mp4`.

### Solo audio (MP3)

Si sólo te interesa el sonido, agregá `--audio` al comando. Matanga extrae la mejor pista de audio disponible y la convierte a **MP3 a 192 kbps** (necesita `ffmpeg`). La resolución no aplica en este modo.

```bash
matanga "https://youtu.be/XXXXXXXXXXX" --audio
matanga "https://youtu.be/XXXXXXXXXXX" --audio --inicio 0:45 --fin 1:39   # solo un tramo del audio
```

El archivo se guarda en el Escritorio con el sufijo `_audio`, por ejemplo `Titulo_audio.mp3`. El modo interactivo no pregunta por esto, así que para audio se usa siempre este flag.

## App de escritorio: SpotDark

Además de la CLI, el proyecto incluye una interfaz gráfica en PyQt6.

```bash
.venv/bin/python spotdark.py
```

Para generar la app de macOS con PyInstaller:

```bash
.venv/bin/pyinstaller SpotDark.spec
```

El resultado queda en `dist/SpotDark.app`.

## Estructura del proyecto

```
.
├── cli.py            # Matanga: banner, modo interactivo y argumentos
├── descargador.py    # Lógica de descarga sobre yt-dlp (usada por la CLI y la app)
├── spotdark.py       # Interfaz gráfica PyQt6
├── SpotDark.spec     # Configuración de PyInstaller para la app de macOS
└── requirements.txt  # Dependencias
```

## Solución de problemas

**Solo baja en baja calidad (por ejemplo 480p).**
YouTube puede limitar los formatos si no hay una sesión válida o si las cookies no se leen. Iniciá sesión en YouTube desde Firefox y volvé a intentar. Mantené `yt-dlp` actualizado, porque YouTube cambia con frecuencia:

```bash
.venv/bin/pip install -U "yt-dlp[default]"
```

**No encuentra las cookies de Firefox.**
Comprobá que Firefox esté instalado, que hayas iniciado sesión en YouTube alguna vez y que macOS le permita a tu terminal acceder a los datos de Firefox.

**Falla al unir video y audio, o al sacar MP3.**
Verificá que `ffmpeg` esté instalado con `ffmpeg -version`.

**`matanga: command not found`.**
Comprobá que `~/.local/bin` esté en tu `PATH` y que el lanzador sea ejecutable.

## Aviso

Usá Matanga solo para contenido que tengas derecho a descargar, y respetá los términos de servicio de YouTube y los derechos de autor de cada creador.
