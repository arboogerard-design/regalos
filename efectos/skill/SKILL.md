---
name: efectos
description: Monta un clip de móvil con uno de seis efectos (cristal, cartel, neon, lista, pegatina, tiempo) y saca el vídeo vertical. Usar cuando el usuario escriba /efectos, o pida «ponle un efecto a este clip», «monta este vídeo», «pon el texto detrás de la persona».
---
# /efectos

Un clip entra, un montaje vertical (1080x1920) sale. Todo se hace en el ordenador del usuario con `efectos.py`; el clip no se sube a ningún sitio.

| Orden | Qué hace |
|---|---|
| `/efectos cristal` | Tarjetas de vidrio con los datos reales del clip, unas detrás de la persona y otras delante |
| `/efectos cartel` | Persona en blanco y negro, disco de color y frase enorme por detrás |
| `/efectos neon` | Apaga el local y enciende un rótulo detrás de la cabeza |
| `/efectos lista` | Lista de pasos que se va marcando |
| `/efectos pegatina` | Recorte con borde blanco, a saltos, sobre papel de color |
| `/efectos tiempo` | Mesa de montaje arriba, el clip abajo |

## Pasos
1. Si no dice qué clip, pregúntaselo. Tiene que salir una persona de cintura para arriba. Hasta 6 segundos va bien (`--dura` lo cambia).
2. Comprueba que hay `ffmpeg` y Python con `opencv-python pillow numpy rembg onnxruntime`. Si falta algo, dile qué es y pide permiso antes de instalarlo. La primera vez `rembg` baja su modelo de recorte (unos 170 MB).
3. Escribe un `textos.json` junto al clip con las palabras de SU negocio. Copia la forma de `textos.json` de esta carpeta. Pregúntale lo que no sepas: no inventes cifras, opiniones ni precios.
4. Saca primero una foto de muestra y mírala tú: `python efectos.py clip.mp4 neon --textos textos.json --foto 1.5`. Si una palabra tapa la cara o se sale, cambia el texto o pon `"neon_y": 200` para moverlo.
5. Saca el vídeo: `python efectos.py clip.mp4 neon --textos textos.json --color "#FF1E56"`. Con `todos` salen los seis.
6. Enséñale el resultado y di qué fichero es. El recorte se guarda en `<clip>_recorte.npz`: el segundo efecto del mismo clip va mucho más rápido.

## Si algo falla
- Recorte malo: el fondo se parece mucho a la ropa, o hay más de una persona. Dilo y pide otro clip.
- Va lento: recortar es lo que más tarda. Baja `--dura`.
