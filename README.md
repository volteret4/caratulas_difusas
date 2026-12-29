# Esmerilao

Juego web: aparece la portada de un disco muy difuminada y se va volviendo nítida poco a poco. Hay que acertar el disco entre 4 opciones; cuanto antes aciertes, más puntos.

**[Instalación](#instalación)** · **[Uso](#uso)** · [Documentación](https://volteret4.github.io/docs/proyectos/caratulas_difusas/)

## Instalación

No hace falta: se juega en la web. Para tener tu propia copia:

```bash
git clone https://github.com/volteret4/caratulas_difusas.git && cd caratulas_difusas
```

```bash
python3 -m http.server 8000
```

Se abre en <http://localhost:8000>.

## Uso

**Versión pública:** <https://volteret4.github.io/caratulas_difusas/>. Pulsa una de las cuatro opciones en cuanto reconozcas la portada. También hay un modo solo con [portadas icónicas](#portadas-icónicas).

## Añadir discos

1. Añade líneas `Artista | Álbum` a `tools/albums.txt`.
2. Ejecuta `python3 tools/build.py` (busca la portada en Deezer, iTunes y Cover Art Archive y regenera `albums.json`; los discos ya resueltos no se vuelven a buscar).
3. Haz commit y push.

## Portadas icónicas

Modo con las portadas que varias webs han elegido como las mejores: Rolling Stone, Billboard, uDiscover Music, MusicRadar y un grupo de webs en español. Se juega con una lista o con todas mezcladas, y al responder se ve en qué listas está el disco y en qué puesto. Enlace directo: `?iconic=all`, `?iconic=rollingstone`, `?iconic=es`…

Las listas están en `tools/iconic.txt` (una sección por web; el formato se explica en la cabecera). Para añadir una web o corregir un disco, edítalo y ejecuta `python3 tools/build_iconic.py`, que regenera `iconic.json`. Conviene mirar las portadas nuevas: a veces las tiendas solo tienen una reedición con otra portada, y entonces se pone la URL buena a mano.

## Ajustes

En `index.html`: `ROUNDS` (rondas por partida), `DURATION` (ms hasta quedar nítida) y `MAX_BLUR` (desenfoque inicial).
