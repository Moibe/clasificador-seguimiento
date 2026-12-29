"""Prueba el clasificador con las fotos de `muestras/`.

    python probar_fotos.py                            todas las de muestras/
    python probar_fotos.py mesa1.jpg otra.jpg         solo esas
    python probar_fotos.py muestras/sinteticas        las de esa carpeta
    python probar_fotos.py --modelo gemini-3.5-flash  con otro modelo

Si en la carpeta de las fotos hay un `esperado.txt`, compara y dice qué faltó y qué sobró:

    mesa1.jpg = acta de nacimiento, INE, certificado de defunción, formato de reclamación
    vacia.jpg =

En `resultados/` deja cada foto con los recuadros dibujados.
"""
import argparse
import io
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import clasificador as cl

AQUI = Path(__file__).parent
MUESTRAS = AQUI / "muestras"
RESULTADOS = AQUI / "resultados"
EXTENSIONES = {".jpg", ".jpeg", ".jfif", ".png", ".webp", ".heic", ".heif"}
# Cuántas fotos se mandan a la vez: acorta la prueba sin acercarse a la cuota de Google.
A_LA_VEZ = 8
COLORES = ("#e11d48", "#2563eb", "#16a34a", "#d97706", "#7c3aed", "#0891b2")

# Otras maneras de escribir un tipo en `esperado.txt`, además de su nombre y su clave.
ALIAS = {
    "ine": "credencial_elector",
    "ife": "credencial_elector",
    "credencial de elector": "credencial_elector",
    "credencial para votar": "credencial_elector",
    "constancia del padron electoral": "constancia_padron",
    "licencia": "licencia_conducir",
    "cedula": "cedula_profesional",
    "cartilla": "cartilla_militar",
    "caratula": "caratula_bancaria",
    "formato": "formato_reclamacion",
}


def _clave(texto: str) -> str:
    """Sin acentos, sin mayúsculas y sin signos, para comparar nombres escritos a mano."""
    return " ".join("".join(c if c.isalnum() else " " for c in cl.sin_acentos(texto)).split())


_POR_NOMBRE = {
    **{_clave(alias): tipo for alias, tipo in ALIAS.items()},
    **{_clave(t.nombre): tipo for tipo, t in cl.TIPOS.items()},
    **{_clave(tipo): tipo for tipo in cl.TIPOS},
}


def leer_esperado(carpeta: Path) -> dict[str, list[str]]:
    """Qué documentos trae cada foto, según `esperado.txt`. Un nombre mal escrito detiene la prueba:
    dejarlo pasar contaría como error del clasificador."""
    archivo = carpeta / "esperado.txt"
    if not archivo.exists():
        return {}
    esperado = {}
    for numero, linea in enumerate(archivo.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not linea.strip() or linea.lstrip().startswith("#"):
            continue
        foto, igual, documentos = linea.partition("=")
        if not igual:
            sys.exit(f"{archivo}, renglón {numero}: falta el signo = entre la foto y sus documentos.")
        nombres = [d.strip() for d in documentos.split(",") if d.strip()]
        raros = [n for n in nombres if _clave(n) not in _POR_NOMBRE]
        if raros:
            validos = ", ".join(t.nombre for t in cl.TIPOS.values())
            sys.exit(f"{archivo}, renglón {numero}: no reconozco {', '.join(raros)}.\nPuedes usar: {validos}.")
        esperado[foto.strip().lower()] = [_POR_NOMBRE[_clave(n)] for n in nombres]
    return esperado


def comparar(esperados: list[str], hallados: list[str]) -> tuple[Counter, Counter, Counter]:
    """`(acertó, faltó, sobró)`, contando repetidos: dos actas esperadas y una hallada es una que faltó."""
    quiero, tengo = Counter(esperados), Counter(hallados)
    return quiero & tengo, quiero - tengo, tengo - quiero


def _nombres(tipos: Counter) -> str:
    return ", ".join(cl.TIPOS[t].nombre + (f" x{n}" if n > 1 else "") for t, n in tipos.items())


def dibujar(foto: bytes, documentos: list[dict], destino: Path) -> None:
    with Image.open(io.BytesIO(foto)) as imagen:
        lado = max(imagen.size)
        lapiz = ImageDraw.Draw(imagen)
        try:
            letra = ImageFont.truetype("arial.ttf", lado // 50)
        except OSError:
            letra = ImageFont.load_default(lado // 50)
        for n, d in enumerate(documentos, 1):
            if not d["caja"]:
                continue
            ymin, xmin, ymax, xmax = d["caja"]
            x0, x1 = (x * imagen.width / 1000 for x in (xmin, xmax))
            y0, y1 = (y * imagen.height / 1000 for y in (ymin, ymax))
            color = COLORES[(n - 1) % len(COLORES)]
            lapiz.rectangle((x0, y0, x1, y1), outline=color, width=max(3, lado // 300))
            etiqueta = f" {n}. {d['nombre']}{' (?)' if d['confirmar'] else ''} "
            lapiz.rectangle(lapiz.textbbox((x0, y0), etiqueta, font=letra), fill=color)
            lapiz.text((x0, y0), etiqueta, font=letra, fill="white")
        imagen.save(destino, quality=88)


def procesar(ruta: Path, modelo: str) -> dict:
    inicio = time.perf_counter()
    try:
        contenido = ruta.read_bytes()
        resultado = cl.clasificar(contenido, modelo)
        dibujar(cl.enderezar(contenido), resultado["documentos"], RESULTADOS / f"{ruta.stem}.jpg")
    except (cl.ErrorClasificar, OSError) as exc:
        return {"error": str(exc)}
    return {**resultado, "segundos": time.perf_counter() - inicio}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    opciones = argparse.ArgumentParser(description="Prueba el clasificador con fotos.")
    opciones.add_argument("fotos", nargs="*", type=Path, help="fotos o carpetas; por omisión, muestras/")
    opciones.add_argument("--modelo", default=cl.MODELO)
    args = opciones.parse_args()

    MUESTRAS.mkdir(exist_ok=True)
    RESULTADOS.mkdir(exist_ok=True)
    fotos = []
    for ruta in args.fotos or [MUESTRAS]:
        fotos += sorted(f for f in ruta.iterdir() if f.suffix.lower() in EXTENSIONES) if ruta.is_dir() else [ruta]
    if not fotos:
        print(f"No hay fotos. Pon algunas en {MUESTRAS}, o genera unas de prueba: python sinteticas/generar.py")
        return 1
    esperados = {carpeta: leer_esperado(carpeta) for carpeta in {f.parent for f in fotos}}

    fallas, perfectas, comparadas, sin_aviso, tokens = 0, 0, 0, 0, Counter()
    acerto, falto, sobro = Counter(), Counter(), Counter()
    with ThreadPoolExecutor(A_LA_VEZ) as hilos:
        for foto, r in zip(fotos, hilos.map(lambda f: procesar(f, args.modelo), fotos)):
            if "error" in r:
                fallas += 1
                print(f"\n{foto.name}\n  NO SE PUDO: {r['error']}")
                continue
            tokens.update(r["tokens"])
            print(f"\n{foto.name}  ({r['segundos']:.1f} s)")
            for n, d in enumerate(r["documentos"], 1):
                duda = "" if not d["confirmar"] else "  (CONFIRMAR: su título no se ve o dice otra cosa)" if d["se_lee"] else "  (CONFIRMAR: no se lee bien)"
                leyenda = f"  «{d['leyenda']}»" if d["leyenda"] else ""
                print(f"  {n}. {d['nombre']}{duda}{leyenda}")
            if not r["documentos"]:
                print("  Ningún documento")
            esperado = esperados[foto.parent].get(foto.name.lower())
            if esperado is None:
                continue
            bien, faltan, sobran = comparar(esperado, [d["tipo"] for d in r["documentos"]])
            comparadas += 1
            perfectas += not faltan and not sobran
            acerto += bien
            falto += faltan
            sobro += sobran
            sin_aviso += (sobran - Counter(d["tipo"] for d in r["documentos"] if d["confirmar"])).total()
            detalle = [f"faltó {_nombres(faltan)}"] * bool(faltan) + [f"sobró {_nombres(sobran)}"] * bool(sobran)
            print(f"  -> {'; '.join(detalle) if detalle else 'todo bien'}")

    print(f"\n{'=' * 60}\nModelo: {args.modelo}. Fotos: {len(fotos)}" + (f" ({fallas} no se pudieron)" if fallas else ""))
    print(f"Tokens: {tokens['entrada']} de entrada, {tokens['salida']} de salida")
    if comparadas:
        print(f"Fotos sin ningún error: {perfectas} de {comparadas}")
        print(f"Documentos reconocidos: {acerto.total()} de {(acerto + falto).total()}; equivocados: {sobro.total()}, de ellos {sin_aviso} sin avisar")
        for tipo in cl.TIPOS:
            total = acerto[tipo] + falto[tipo]
            if total or sobro[tipo]:
                de_mas = f", {sobro[tipo]} de más" if sobro[tipo] else ""
                print(f"  {cl.TIPOS[tipo].nombre}: {acerto[tipo]} de {total}{de_mas}")
    print(f"Fotos con recuadros: {RESULTADOS}")
    return 1 if fallas else 0


if __name__ == "__main__":
    raise SystemExit(main())
