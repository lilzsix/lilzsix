"""Copia las novedades de la última Release de MotorHood Mapa entre los marcadores del README."""
import json
import re
import sys
from datetime import datetime

INICIO = "<!-- NOVEDADES:INICIO -->"
FIN = "<!-- NOVEDADES:FIN -->"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
MAX_PUNTOS = 5


def extraer_novedades(body: str) -> list[str]:
    """Devuelve los puntos de la sección «Novedades» de la Release (o todos si no la hay)."""
    lineas = body.replace("\r\n", "\n").split("\n")
    puntos, dentro, hay_seccion = [], False, False
    for linea in lineas:
        limpia = linea.strip()
        if re.match(r"^(\*\*|#+\s*)novedades", limpia, re.IGNORECASE):
            dentro, hay_seccion = True, True
            continue
        if dentro and (limpia.startswith("**") or limpia.startswith("#")):
            break
        if dentro and limpia.startswith(("- ", "* ")):
            puntos.append(limpia[2:].strip())
    if not hay_seccion:
        puntos = [l.strip()[2:].strip() for l in lineas if l.strip().startswith(("- ", "* "))]
    return puntos[:MAX_PUNTOS]


def main() -> None:
    release_path, readme_path = sys.argv[1], sys.argv[2]
    with open(release_path, encoding="utf-8") as f:
        release = json.load(f)
    with open(readme_path, encoding="utf-8") as f:
        readme = f.read()

    if INICIO not in readme or FIN not in readme:
        sys.exit("No encuentro los marcadores de novedades en el README")

    fecha = datetime.fromisoformat(release["publishedAt"].replace("Z", "+00:00"))
    fecha_txt = f"{fecha.day} de {MESES[fecha.month - 1]} de {fecha.year}"
    puntos = extraer_novedades(release.get("body") or "") or ["Mejoras y correcciones."]

    bloque = "\n".join([
        INICIO,
        f'<p><b>🆕 <a href="{release["url"]}">{release["tagName"]}</a></b> · {fecha_txt}</p>',
        "",
        *[f"- {p}" for p in puntos],
        FIN,
    ])
    nuevo = re.sub(re.escape(INICIO) + r".*?" + re.escape(FIN), lambda _: bloque, readme, flags=re.S)

    with open(readme_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(nuevo)


if __name__ == "__main__":
    main()
