"""Fotos sintéticas: varias hojas sobre una mesa, como las tomaría alguien con su celular.

    python sinteticas/generar.py
    python probar_fotos.py muestras/sinteticas

Deja las fotos y su `esperado.txt` en `muestras/sinteticas/`, que no se sube al repo.
Las hojas (`hojas.py`) se dibujan con Edge o Chrome sin abrir ventana; la mesa, las
sombras, la luz y la inclinación se ponen aquí.
"""
import random
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import NamedTuple

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

AQUI = Path(__file__).parent
sys.path[:0] = [str(AQUI), str(AQUI.parent)]
from hojas import CSS, HOJAS  # noqa: E402

SALIDA = AQUI.parent / "muestras" / "sinteticas"
NAVEGADORES = (
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
)
NITIDEZ = 1.25  # pixeles de imagen por cada pixel de CSS; más no se nota en la foto y tarda el doble
COLUMNAS = 6
# Más grandes no sirven de nada: el clasificador las reduce a este tamaño (`LADO_MAXIMO`).
LADO_LARGO, LADO_CORTO = 2400, 1800
MARGEN = 0.125  # mesa que sobra alrededor de lo que se ve, para poder inclinar la cámara


class Foto(NamedTuple):
    nombre: str
    mesa: str
    # hoja, centro x, centro y (de 0 a 1 en lo que se ve) y giro. La primera queda hasta abajo.
    hojas: list[tuple[str, float, float, float]]
    vertical: bool = False
    px_por_mm: float = 3.1  # qué tan de cerca se tomó
    inclinacion: float = 0.05
    luz: float = 1.0
    calida: bool = False
    borrosa: float = 0.7
    lado: int = LADO_LARGO
    calidad: int = 85
    de_lado: bool = False  # guardada girada y con la nota EXIF, como hacen los celulares


FOTOS = [
    Foto("01_asegurado_completo", "madera", [("acta_nacimiento_asegurado", 0.17, 0.31, -3), ("acta_defuncion", 0.48, 0.33, 2), ("certificado_defuncion", 0.80, 0.33, -2), ("ine_asegurado", 0.38, 0.79, 8)]),
    Foto("02_beneficiario_completo", "blanca", [("acta_nacimiento_antigua", 0.17, 0.34, 4), ("formato_reclamacion", 0.49, 0.35, -2), ("estado_de_cuenta", 0.81, 0.35, 3), ("ine_beneficiaria", 0.24, 0.81, -6)], inclinacion=0.07),
    Foto("03_apoyo_adicional", "oscura", [("ine_copia", 0.15, 0.31, 2), ("certificado_defuncion", 0.43, 0.36, -4), ("caratula_de_contrato", 0.86, 0.58, -5), ("formato_reclamacion", 0.71, 0.33, 3), ("ine_beneficiaria", 0.38, 0.83, 10)], calida=True),
    Foto("04_por_whatsapp", "madera", [("acta_defuncion", 0.27, 0.24, -2), ("solicitud_de_pago", 0.74, 0.25, 3), ("caratula_de_contrato", 0.28, 0.70, 2), ("pasaporte", 0.74, 0.67, -5)], vertical=True, px_por_mm=3.45, lado=1600, calidad=58, borrosa=0.9),
    Foto("05_giradas", "mantel", [("certificado_defuncion", 0.21, 0.32, 90), ("acta_nacimiento_beneficiaria", 0.55, 0.34, 180), ("constancia_padron", 0.85, 0.37, -6), ("licencia", 0.17, 0.76, -15)], de_lado=True),
    Foto("06_otras_identificaciones", "granito", [("cedula_hoja", 0.16, 0.33, 3), ("cartilla", 0.49, 0.24, -4), ("acta_defuncion", 0.83, 0.34, 2), ("estado_de_cuenta", 0.50, 0.72, -88)], inclinacion=0.03),
    Foto("07_dos_de_cada_una", "blanca", [("acta_nacimiento_asegurado", 0.27, 0.26, 1), ("acta_nacimiento_beneficiaria", 0.74, 0.27, -2), ("ine_asegurado", 0.28, 0.66, 5), ("ine_beneficiaria", 0.70, 0.68, -8)], vertical=True, px_por_mm=3.45, de_lado=True, calida=True),
    Foto("08_encimadas", "oscura", [("acta_defuncion", 0.33, 0.42, -6), ("certificado_defuncion", 0.50, 0.47, 4), ("estado_de_cuenta", 0.68, 0.44, -3), ("ine_asegurado", 0.43, 0.70, 12)], px_por_mm=3.45),
    Foto("09_con_papeles_de_mas", "granito", [("recibo_luz", 0.17, 0.34, -3), ("curp", 0.48, 0.35, 2), ("acta_nacimiento_antigua", 0.81, 0.35, -4), ("ine_asegurado", 0.50, 0.83, 5)], lado=1600, calidad=62),
    Foto("10_parecidos", "madera", [("poliza", 0.16, 0.32, 2), ("solicitud_seguro", 0.45, 0.34, -3), ("acta_matrimonio", 0.70, 0.74, -86), ("solicitud_de_pago", 0.80, 0.30, 2)]),
    Foto("11_oscura_y_movida", "madera", [("formato_reclamacion", 0.19, 0.38, -5), ("acta_defuncion", 0.52, 0.39, 3), ("pasaporte_cerrado", 0.83, 0.30, 8), ("cedula_tarjeta", 0.82, 0.72, -6)], luz=0.45, borrosa=1.7, lado=2000, calidad=65, calida=True),
    Foto("12_cortadas", "blanca", [("certificado_defuncion", 0.05, 0.38, 3), ("acta_nacimiento_asegurado", 0.42, 0.13, -2), ("estado_de_cuenta", 0.96, 0.38, -4), ("licencia", 0.68, 0.74, 12)], inclinacion=0.08),
]


# ── Las hojas ────────────────────────────────────────────────────────────────────────────


def _navegador() -> str:
    for ruta in NAVEGADORES:
        if Path(ruta).exists():
            return ruta
    sys.exit("Hace falta Edge o Chrome para dibujar las hojas.")


def dibujar_hojas(carpeta: Path) -> None:
    """Deja cada hoja en `carpeta/<nombre>.png`. Van todas en una página: abrir el navegador es lo que tarda."""
    casilla_x, casilla_y = (max(getattr(h, lado) for h in HOJAS.values()) + 20 for lado in ("ancho", "alto"))
    lugares = {n: (i % COLUMNAS * casilla_x, i // COLUMNAS * casilla_y) for i, n in enumerate(HOJAS)}
    partes = [f'<div class="h" style="left:{x}px;top:{y}px;width:{HOJAS[n].ancho}px;height:{HOJAS[n].alto}px">{HOJAS[n].html}</div>' for n, (x, y) in lugares.items()]
    html, png = carpeta / "hojas.html", carpeta / "hojas.png"
    html.write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>{"".join(partes)}', encoding="utf-8")
    renglones = -(-len(HOJAS) // COLUMNAS)
    subprocess.run(
        [_navegador(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--disable-extensions", "--disable-sync", "--disable-background-networking",
         f"--user-data-dir={carpeta / 'perfil'}", f"--force-device-scale-factor={NITIDEZ}",
         # De más a propósito: parte de la ventana se la queda el navegador y cortaría la última hoja.
         f"--window-size={COLUMNAS * casilla_x + 100},{renglones * casilla_y + 250}", f"--screenshot={png}", html.as_uri()],
        check=True, capture_output=True, timeout=90,
    )
    with Image.open(png) as todo:
        if todo.height < renglones * casilla_y * NITIDEZ:
            sys.exit(f"El navegador cortó la imagen ({todo.size}): baja NITIDEZ o sube COLUMNAS.")
        for n, (x, y) in lugares.items():
            todo.crop(tuple(round(v * NITIDEZ) for v in (x, y, x + HOJAS[n].ancho, y + HOJAS[n].alto))).convert("RGB").save(carpeta / f"{n}.png", compress_level=1)


def _hoja(nombre: str, carpeta: Path, px_por_mm: float, azar: random.Random) -> Image.Image:
    """La hoja del tamaño que le toca: el papel con dobleces, el plástico con esquinas redondas y brillo."""
    h = HOJAS[nombre]
    ancho = round(h.mm * px_por_mm)
    with Image.open(carpeta / f"{nombre}.png") as original:
        hoja = original.resize((ancho, round(ancho * h.alto / h.ancho)), Image.Resampling.LANCZOS)
    encima = Image.new("RGBA", hoja.size, (0, 0, 0, 0))
    lapiz = ImageDraw.Draw(encima)
    alfa = Image.new("L", hoja.size, 255)
    if h.plastico:
        alfa.paste(0, (0, 0, *hoja.size))
        ImageDraw.Draw(alfa).rounded_rectangle((0, 0, hoja.width - 1, hoja.height - 1), hoja.width // 24, fill=255)
        x, y = azar.uniform(0.2, 0.8) * hoja.width, azar.uniform(0.1, 0.5) * hoja.height
        lapiz.ellipse((x - ancho * 0.16, y - ancho * 0.05, x + ancho * 0.16, y + ancho * 0.05), fill=(255, 255, 255, 130))
        encima = encima.filter(ImageFilter.GaussianBlur(ancho / 22))
    else:
        for corte in azar.choice(((1 / 3, 2 / 3), (0.5,), ())):
            y = round(hoja.height * corte)
            lapiz.rectangle((0, y - 10, hoja.width, y), fill=(0, 0, 0, 26))
            lapiz.rectangle((0, y, hoja.width, y + 9), fill=(255, 255, 255, 70))
        encima = encima.filter(ImageFilter.GaussianBlur(3))
    hoja.paste(encima, (0, 0), encima)
    hoja.putalpha(alfa)
    return hoja


# ── La foto ──────────────────────────────────────────────────────────────────────────────


def _mesa(estilo: str, ancho: int, alto: int) -> Image.Image:
    grande = Image.Resampling.BICUBIC
    if estilo in ("madera", "oscura"):
        tonos = ("#7a5230", "#b98a5a") if estilo == "madera" else ("#2a1d16", "#54402f")
        return ImageOps.colorize(Image.effect_noise((ancho // 160, alto // 5), 70).resize((ancho, alto), grande), *tonos)
    if estilo == "granito":
        return ImageOps.colorize(Image.effect_noise((ancho // 5, alto // 5), 90).resize((ancho, alto), grande), "#3d3c3e", "#b9b4ae")
    if estilo == "blanca":
        return ImageOps.colorize(Image.effect_noise((ancho // 40, alto // 40), 20).resize((ancho, alto), grande), "#cfccc6", "#efede9")
    mantel = Image.new("RGB", (ancho, alto), "#f1ece2")
    lapiz = ImageDraw.Draw(mantel, "RGBA")
    for p in range(0, max(ancho, alto), 180):
        lapiz.rectangle((p, 0, p + 90, alto), fill=(176, 48, 52, 105))
        lapiz.rectangle((0, p, ancho, p + 90), fill=(176, 48, 52, 105))
    return mantel


def _poner(mesa: Image.Image, cosa: Image.Image, x: float, y: float, giro: float) -> None:
    cosa = cosa.rotate(giro, expand=True, resample=Image.Resampling.BICUBIC)
    izquierda, arriba = round(x - cosa.width / 2), round(y - cosa.height / 2)
    alfa = cosa.getchannel("A")
    sombra = Image.new("L", (cosa.width + 80, cosa.height + 80), 0)
    sombra.paste(alfa.point(lambda v: v * 0.5), (40, 40))
    sombra = sombra.filter(ImageFilter.GaussianBlur(10))
    mesa.paste((18, 12, 8), (izquierda - 40 + 8, arriba - 40 + 10), sombra)
    mesa.paste(cosa, (izquierda, arriba), alfa)


def _pluma(px_por_mm: float) -> Image.Image:
    largo, grueso = round(140 * px_por_mm), round(9 * px_por_mm)
    pluma = Image.new("RGBA", (largo, grueso), (0, 0, 0, 0))
    lapiz = ImageDraw.Draw(pluma)
    lapiz.rounded_rectangle((0, 0, largo * 0.9, grueso - 1), grueso // 2, fill="#1d3f8f")
    lapiz.polygon(((largo * 0.88, 0), (largo * 0.88, grueso), (largo - 1, grueso / 2)), fill="#c9c9c9")
    return pluma


def _luz(foto: Image.Image, f: Foto, azar: random.Random) -> Image.Image:
    """Un lado más claro que el otro, la sombra de quien toma la foto y el tono del foco."""
    # Se calcula en chico y se agranda: la luz cambia despacio y así cuesta mucho menos.
    ancho, alto = foto.width // 8, foto.height // 8
    x, y = azar.randint(ancho // 4, ancho * 3 // 4), azar.randint(alto // 4, alto * 3 // 4)
    claro = ImageOps.invert(Image.radial_gradient("L").resize((ancho * 2, alto * 2))).crop((x, y, x + ancho, y + alto))
    claro = claro.point(lambda v: min(255, int((150 + v * 0.55) * f.luz)))
    persona = Image.new("L", (ancho, alto), 255)
    esquina = azar.choice((0, ancho))
    ImageDraw.Draw(persona).ellipse((esquina - ancho * 0.33, alto * 0.63, esquina + ancho * 0.33, alto * 1.4), fill=185)
    claro = ImageChops.multiply(claro, persona.filter(ImageFilter.GaussianBlur(ancho / 15)))
    tono = (1.0, 0.92, 0.76) if f.calida else (0.98, 0.99, 1.0)
    luz = Image.merge("RGB", [claro.point(lambda v, t=t: int(v * t)) for t in tono])
    return ImageChops.multiply(foto, luz.resize(foto.size, Image.Resampling.BICUBIC))


def tomar(f: Foto, carpeta: str) -> str:
    azar = random.Random(f.nombre)
    ancho, alto = (LADO_CORTO, LADO_LARGO) if f.vertical else (LADO_LARGO, LADO_CORTO)
    mx, my = round(ancho * MARGEN), round(alto * MARGEN)
    mesa = _mesa(f.mesa, ancho + 2 * mx, alto + 2 * my)
    if azar.random() < 0.5:
        _poner(mesa, _pluma(f.px_por_mm), mx + ancho * azar.uniform(0.6, 0.8), my + alto * 0.93, azar.uniform(-25, 25))
    for nombre, x, y, giro in f.hojas:
        _poner(mesa, _hoja(nombre, Path(carpeta), f.px_por_mm, azar), mx + x * ancho, my + y * alto, giro)
    # Desde abajo de la mesa, lo de arriba queda más lejos: se ve más chico.
    t = round(ancho * f.inclinacion)
    foto = mesa.transform((ancho, alto), Image.Transform.QUAD, (mx - t, my, mx + t, my + alto, mx + ancho - t, my + alto, mx + ancho + t, my), Image.Resampling.BICUBIC)
    foto = _luz(foto, f, azar)
    foto.thumbnail((f.lado, f.lado), Image.Resampling.LANCZOS)
    foto = foto.filter(ImageFilter.GaussianBlur(f.borrosa))
    grano = Image.effect_noise(foto.size, 14 if f.luz < 0.7 else 7)
    foto = ImageChops.overlay(foto, Image.merge("RGB", [grano] * 3))
    exif = Image.Exif()
    if f.de_lado:
        foto = foto.rotate(90, expand=True)
        exif[0x0112] = 6
    foto.save(SALIDA / f"{f.nombre}.jpg", quality=f.calidad, exif=exif)
    return f.nombre


def main() -> None:
    from clasificador import TIPOS

    sys.stdout.reconfigure(encoding="utf-8")
    SALIDA.mkdir(parents=True, exist_ok=True)
    # En Windows el navegador puede tardar en soltar su perfil: que eso no tire la prueba.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as carpeta:
        dibujar_hojas(Path(carpeta))
        with ProcessPoolExecutor(6) as procesos:
            for nombre in procesos.map(tomar, FOTOS, [carpeta] * len(FOTOS)):
                print(f"  {nombre}.jpg")
    renglones = [f"{f.nombre}.jpg = {', '.join(TIPOS[HOJAS[h].tipo].nombre for h, *_ in f.hojas)}" for f in FOTOS]
    (SALIDA / "esperado.txt").write_text("\n".join(renglones) + "\n", encoding="utf-8")
    print(f"{len(FOTOS)} fotos en {SALIDA}")


if __name__ == "__main__":
    main()
