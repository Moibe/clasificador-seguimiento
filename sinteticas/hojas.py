"""Cómo se ve cada hoja sintética, en HTML.

Imitan la distribución de los documentos reales (dónde va el título, qué secciones trae,
qué se llena a mano), no su diseño oficial: los datos, los bancos y las aseguradoras son
inventados, los escudos son un círculo cualquiera y todas dicen que son un ejemplo sin
validez. Sirven para avanzar mientras no hay fotos reales.
"""
import random
from typing import NamedTuple


class Hoja(NamedTuple):
    tipo: str  # clave de `clasificador.TIPOS`
    ancho: int
    alto: int
    mm: int  # ancho real: una credencial mide 86 y una hoja carta 216
    html: str
    plastico: bool = False


CSS = """
*{box-sizing:border-box;margin:0}
body{background:transparent}
.h{position:absolute;top:0;overflow:hidden;font:12px Arial,sans-serif;color:#1b1b1b;background:#fdfcf8}
.c{text-align:center}.b{font-weight:700}.s{font-family:Georgia,serif}
.f{display:flex}
.man{font-family:'Segoe Script','Ink Free',cursive;color:#1c3f94}
.maq{font-family:'Courier New',monospace}
.marca{position:absolute;left:-15%;right:-15%;top:47%;text-align:center;transform:rotate(-24deg);font:700 54px Arial;letter-spacing:4px;color:rgba(110,110,110,.14)}
.id .marca{font-size:40px;color:rgba(170,20,20,.24)}
.pie{position:absolute;bottom:5px;left:0;right:0;text-align:center;font:8px Arial;color:#8a8a8a}
"""

ASEGURADO = {"nombre": "ROBERTO", "ap1": "EJEMPLO", "ap2": "FICTICIO", "sexo": "HOMBRE", "nac": "30/02/1950", "curp": "EEFR500230HXXXXX00", "clave": "EJFCRB50023000H000", "pelo": "#8d8d8d"}
BENEFICIARIA = {"nombre": "LAURA", "ap1": "EJEMPLO", "ap2": "INVENTADA", "sexo": "MUJER", "nac": "31/04/1978", "curp": "EEIL780431MXXXXX00", "clave": "EJINLR78043100M000", "pelo": "#3a2418"}
_azar = random.Random(7)


def _completo(p):
    return f"{p['nombre']} {p['ap1']} {p['ap2']}"


# ── Piezas ───────────────────────────────────────────────────────────────────────────────


def _qr(lado):
    """Parece un código QR, pero son cuadros al azar: no se puede leer."""
    n = 27
    cuadros = "".join(f'<rect x="{x}" y="{y}" width="1" height="1"/>' for x in range(n) for y in range(n) if _azar.random() < 0.48 and not ((x < 8 or x > n - 9) and y < 8 or x < 8 and y > n - 9))
    ojos = "".join(f'<path d="M{x} {y}h7v7h-7z M{x + 1} {y + 1}v5h5v-5z M{x + 2} {y + 2}h3v3h-3z" fill-rule="evenodd"/>' for x, y in ((0, 0), (n - 7, 0), (0, n - 7)))
    return f'<svg width="{lado}" height="{lado}" viewBox="0 0 {n} {n}" shape-rendering="crispEdges">{cuadros}{ojos}</svg>'


def _barras(ancho, alto):
    x, partes = 0, []
    while x < ancho:
        g = _azar.choice((1, 1, 2, 3))
        partes.append(f'<rect x="{x}" width="{g}" height="{alto}"/>')
        x += g + _azar.choice((1, 2, 2, 3))
    return f'<svg width="{ancho}" height="{alto}">{"".join(partes)}</svg>'


def _escudo(lado, color="#6b5a3a"):
    return (
        f'<svg width="{lado}" height="{lado}" viewBox="0 0 100 100" fill="none" stroke="{color}"><circle cx="50" cy="50" r="46" stroke-width="3"/><circle cx="50" cy="50" r="36" stroke-width="1.5"/>'
        f'<path d="M50 22l7 18h19l-15 12 6 19-17-11-17 11 6-19-15-12h19z" fill="{color}" opacity=".55"/></svg>'
    )


def _retrato(ancho, alto, pelo="#3a2418", fondo="#e9edf0"):
    return (
        f'<svg width="{ancho}" height="{alto}" viewBox="0 0 80 100" preserveAspectRatio="xMidYMid slice"><rect width="80" height="100" fill="{fondo}"/><path d="M4 100c0-24 16-30 36-30s36 6 36 30z" fill="#46566b"/>'
        f'<rect x="32" y="54" width="16" height="20" fill="#c99b7a"/><ellipse cx="40" cy="42" rx="18" ry="23" fill="#d8ab8a"/><path d="M21 42c-3-26 10-30 19-30s23 4 19 30c-3-12-8-16-19-16s-16 4-19 16z" fill="{pelo}"/>'
        '<circle cx="33" cy="42" r="2" fill="#2b2b2b"/><circle cx="47" cy="42" r="2" fill="#2b2b2b"/><path d="M34 54q6 3 12 0" stroke="#8c4a3c" stroke-width="1.6" fill="none"/></svg>'
    )


def _huella(ancho, alto):
    vueltas = "".join(f'<ellipse cx="50" cy="62" rx="{r}" ry="{r * 1.35:.0f}" stroke-dasharray="{_azar.randint(14, 40)} {_azar.randint(2, 6)}"/>' for r in range(5, 44, 4))
    return f'<svg width="{ancho}" height="{alto}" viewBox="0 0 100 125" fill="none" stroke="#2c2c3a" stroke-width="2">{vueltas}</svg>'


def _firma(ancho=130, color="#1c3f94"):
    y = [_azar.randint(6, 34) for _ in range(9)]
    trazo = "M4 28" + "".join(f" Q{10 + i * 14} {y[i]} {18 + i * 14} {_azar.randint(12, 30)}" for i in range(9))
    return f'<svg width="{ancho}" height="{ancho * 0.3:.0f}" viewBox="0 0 140 42" fill="none" stroke="{color}" stroke-width="1.8"><path d="{trazo}"/></svg>'


def _sello(texto, color="#5b3f8f", lado=130):
    return (
        f'<svg width="{lado}" height="{lado}" viewBox="0 0 120 120" fill="none" stroke="{color}" opacity=".6"><circle cx="60" cy="60" r="55" stroke-width="3"/><circle cx="60" cy="60" r="38" stroke-width="1.5"/>'
        f'<text x="60" y="58" text-anchor="middle" font-family="Arial" font-size="11" font-weight="700" fill="{color}" stroke="none">{texto}</text><text x="60" y="73" text-anchor="middle" font-family="Arial" font-size="9" fill="{color}" stroke="none">EJEMPLO</text></svg>'
    )


def _campo(etiqueta, valor, ancho=1.0, clase="maq", tam=13, linea="#c4c4c4"):
    return f'<div style="flex:{ancho};padding:3px 6px;border-bottom:1px solid {linea};min-width:0"><div style="font-size:8.5px;color:#5c5c5c">{etiqueta}</div><div class="{clase}" style="font-size:{tam}px;min-height:{tam + 3}px;white-space:nowrap">{valor}</div></div>'


def _fila(*campos):
    return f'<div class="f">{"".join(campos)}</div>'


def _fin(cuerpo):
    return cuerpo + '<div class="marca">EJEMPLO SIN VALIDEZ</div><div class="pie">Documento ficticio para pruebas. Sin validez.</div>'


# ── Actas del Registro Civil ─────────────────────────────────────────────────────────────


def _acta(titulo, registro, secciones):
    lado = "".join(
        f'<div style="border:1px solid #9dad8b;margin-bottom:4px"><div class="c" style="background:#e3ead7;font-size:8.5px;padding:1px">{e}</div><div class="maq c" style="font-size:12px;padding:2px">{v}</div></div>' for e, v in registro
    )
    cuerpo = "".join(f'<div class="b" style="background:#dfe7d2;font-size:11.5px;padding:3px 8px;margin-top:9px">{t}</div>{"".join(filas)}' for t, filas in secciones)
    return _fin(
        '<div style="position:absolute;inset:0;background:repeating-linear-gradient(60deg,#f6f7ec 0 3px,#fcfcf6 3px 7px)"></div><div style="position:absolute;inset:14px;border:10px double #7d9468"></div><div style="position:absolute;inset:31px;border:1px solid #a9b898"></div>'
        f'<div style="position:absolute;inset:46px 54px"><div class="f" style="gap:22px"><div class="c" style="flex:1.2">{_escudo(96)}<div class="s" style="font-size:20px;margin-top:6px">Estados Unidos Mexicanos</div><div class="s b" style="font-size:30px;margin-top:6px">{titulo}</div></div><div style="flex:1">{lado}</div></div>{cuerpo}'
        f'<div class="b" style="background:#dfe7d2;font-size:11.5px;padding:3px 8px;margin-top:9px">Certificación</div><div class="f" style="gap:16px;margin-top:8px">{_qr(118)}<div style="font-size:9.5px;line-height:1.5">Se extiende la presente copia certificada, con fundamento en las disposiciones aplicables del Código Civil del Estado Ejemplo. La firma electrónica con la que cuenta es vigente a la fecha de expedición.'
        f'<div class="maq" style="font-size:9px;margin-top:6px;word-break:break-all">RUpFTVBMTyBTSU4gVkFMSURFWg RUpFTVBMTyBTSU4gVkFMSURFWg RUpFTVBMTyBTSU4gVkFMSURFWg</div><div class="c" style="margin-top:6px">{_firma()}<br>Oficial del Registro Civil</div></div></div></div>'
    )


def _personales(p, extra):
    return [_fila(_campo("Nombre(s)", p["nombre"]), _campo("Primer apellido", p["ap1"]), _campo("Segundo apellido", p["ap2"])), *extra]


def _filiacion():
    return [_fila(_campo("Nombre(s), primer y segundo apellido", "PADRE EJEMPLO FICTICIO", 2), _campo("Nacionalidad", "MEXICANA")), _fila(_campo("Nombre(s), primer y segundo apellido", "MADRE EJEMPLO FICTICIA", 2), _campo("Nacionalidad", "MEXICANA"))]


def acta_nacimiento(p):
    return _acta(
        "Acta de Nacimiento",
        [("Identificador electrónico", "00000000000000000000"), ("Clave Única de Registro de Población", p["curp"]), ("Número de certificado de nacimiento", "000000000"), ("Entidad de registro", "ESTADO EJEMPLO"), ("Oficialía &nbsp; Libro &nbsp; Número de acta", "0001 &nbsp; 0 &nbsp; 00000")],
        [
            ("Datos de la persona registrada", _personales(p, [_fila(_campo("Sexo", p["sexo"]), _campo("Fecha de nacimiento", p["nac"]), _campo("Lugar de nacimiento", "MUNICIPIO EJEMPLO"))])),
            ("Datos de filiación de la persona registrada", _filiacion()),
            ("Anotaciones marginales", ['<div class="maq" style="padding:8px 6px 34px">Sin anotaciones marginales.</div>']),
        ],
    )


def acta_defuncion():
    p = ASEGURADO
    return _acta(
        "Acta de Defunción",
        [("Identificador electrónico", "00000000000000000000"), ("Clave Única de Registro de Población", p["curp"]), ("Número de certificado de defunción", "000000000"), ("Entidad de registro", "ESTADO EJEMPLO"), ("Oficialía &nbsp; Libro &nbsp; Número de acta", "0002 &nbsp; 0 &nbsp; 00000")],
        [
            ("Datos de la persona fallecida", _personales(p, [_fila(_campo("Sexo", p["sexo"]), _campo("Edad", "76 AÑOS"), _campo("Estado civil", "CASADO"), _campo("Nacionalidad", "MEXICANA"))])),
            ("Datos del fallecimiento", [_fila(_campo("Fecha de defunción", "30/02/2026"), _campo("Hora", "00:00"), _campo("Lugar", "MUNICIPIO EJEMPLO", 1.6)), _fila(_campo("Causas de la defunción", "CAUSA DE EJEMPLO", 2), _campo("Destino", "INHUMACIÓN")), _fila(_campo("Nombre del médico que certificó", "MÉDICO EJEMPLO", 2), _campo("Cédula profesional", "0000000"))]),
            ("Datos de filiación de la persona fallecida", _filiacion()),
        ],
    )


def acta_matrimonio():
    return _acta(
        "Acta de Matrimonio",
        [("Identificador electrónico", "00000000000000000000"), ("Entidad de registro", "ESTADO EJEMPLO"), ("Régimen patrimonial", "SOCIEDAD CONYUGAL"), ("Oficialía &nbsp; Libro &nbsp; Número de acta", "0003 &nbsp; 0 &nbsp; 00000")],
        [("Datos de los contrayentes", [*_personales(ASEGURADO, []), *_personales(BENEFICIARIA, [])]), ("Datos de los padres de los contrayentes", _filiacion()), ("Anotaciones marginales", ['<div class="maq" style="padding:8px 6px 60px">Sin anotaciones marginales.</div>'])],
    )


def acta_nacimiento_antigua():
    p = BENEFICIARIA
    renglones = [
        ("NOMBRE DEL REGISTRADO", _completo(p)), ("FECHA DE NACIMIENTO", "31 DE ABRIL DE 1978   HORA: 00:00"), ("LUGAR DE NACIMIENTO", "MUNICIPIO EJEMPLO, ESTADO EJEMPLO"),
        ("SEXO", "FEMENINO      FUE PRESENTADO: VIVO"), ("COMPARECIÓ", "AMBOS PADRES"), ("NOMBRE DEL PADRE", "PADRE EJEMPLO FICTICIO   EDAD: 30"), ("NOMBRE DE LA MADRE", "MADRE INVENTADA FICTICIA   EDAD: 28"),
        ("ABUELO PATERNO", "ABUELO EJEMPLO"), ("ABUELA PATERNA", "ABUELA FICTICIA"), ("TESTIGO", "TESTIGO DE EJEMPLO UNO"), ("TESTIGO", "TESTIGO DE EJEMPLO DOS"),
    ]
    filas = "".join(f'<div style="border-bottom:1px dotted #777;padding:7px 2px"><span style="font:9.5px Georgia;color:#3d5a3d">{e}: </span><span class="maq b" style="font-size:14px;color:#23233a">{v}</span></div>' for e, v in renglones)
    return _fin(
        '<div style="position:absolute;inset:0;background:linear-gradient(160deg,#f4ecd2,#ece1bf 60%,#f1e8cb)"></div><div style="position:absolute;inset:20px;border:14px ridge #6f9a78"></div>'
        f'<div style="position:absolute;inset:60px 70px"><div class="c s">{_escudo(74, "#3d5a3d")}<div style="font-size:15px;letter-spacing:2px;margin-top:6px">ESTADO LIBRE Y SOBERANO EJEMPLO</div><div style="font-size:17px;margin-top:3px">DIRECCIÓN DEL REGISTRO CIVIL</div><div class="b" style="font-size:27px;letter-spacing:3px;margin:10px 0;color:#2f4f38">ACTA DE NACIMIENTO</div></div>'
        f'<div class="s" style="font-size:11.5px;line-height:1.7;margin-bottom:8px">EN NOMBRE DEL ESTADO EJEMPLO Y COMO OFICIAL DEL REGISTRO CIVIL, CERTIFICO QUE EN EL LIBRO NÚM. <span class="maq b">00</span> A FOJA <span class="maq b">000</span> SE ENCUENTRA ASENTADA EL ACTA NÚM. <span class="maq b">0000</span>, LEVANTADA EL <span class="maq b">31 DE JUNIO DE 1978</span>, EN LA QUE SE CONTIENEN LOS SIGUIENTES DATOS:</div>{filas}'
        f'<div class="f" style="margin-top:26px;justify-content:space-around;align-items:center">{_sello("REGISTRO CIVIL")}<div class="c s" style="font-size:11px">{_firma(170, "#222")}<br>EL OFICIAL DEL REGISTRO CIVIL</div></div></div>'
    )


# ── Certificado de defunción (Secretaría de Salud, se llena a mano) ──────────────────────


def certificado_defuncion():
    p, tono = ASEGURADO, "#8a3346"

    def celda(etiqueta, valor="", ancho=1.0, opciones=()):
        cuadros = " &nbsp; ".join(f'<span style="display:inline-block;width:10px;height:10px;border:1px solid {tono};vertical-align:-1px;text-align:center;font:700 10px/8px Arial;color:#1c3f94">{"X" if x else ""}</span> {o}' for o, x in opciones)
        return f'<div style="flex:{ancho};border-right:1px solid #cf9aa6;padding:2px 5px;min-width:0"><div style="font-size:7.5px;color:{tono}">{etiqueta}</div><div class="man" style="font-size:12.5px;white-space:nowrap;min-height:17px">{valor}</div><div style="font-size:8px;color:#444">{cuadros}</div></div>'

    def bloque(rotulo, *filas):
        return f'<div class="f" style="border:1.5px solid {tono};margin-bottom:4px"><div style="width:25px;background:#f2dbe0;writing-mode:vertical-rl;transform:rotate(180deg);text-align:center;font:700 8.5px Arial;color:{tono};padding:4px">{rotulo}</div><div style="flex:1">{"".join(f"""<div class="f" style="border-bottom:1px solid #cf9aa6">{"".join(f)}</div>""" for f in filas)}</div></div>'

    return _fin(
        f'<div style="position:absolute;inset:26px 30px"><div class="f" style="align-items:center;border:1.5px solid {tono};padding:7px 12px;margin-bottom:4px">{_escudo(52, tono)}<div style="flex:1" class="c"><div style="font-size:12px;letter-spacing:1px">SECRETARÍA DE SALUD</div><div class="b" style="font-size:23px;color:{tono}">CERTIFICADO DE DEFUNCIÓN</div><div style="font-size:8px">ANTES DE LLENAR LEA LAS INSTRUCCIONES EN EL REVERSO</div></div><div class="c" style="font-size:9px">FOLIO<div class="maq b" style="font-size:18px;color:#c01f2f">000000000</div></div></div>'
        + bloque("DEL FALLECIDO(A)", [celda("1. Nombre(s)", "Roberto"), celda("Primer apellido", "Ejemplo"), celda("Segundo apellido", "Ficticio")], [celda("2. CURP", p["curp"], 1.6), celda("3. Sexo", "", 1, (("Hombre", 1), ("Mujer", 0), ("Se ignora", 0)))], [celda("4. Nacionalidad", "Mexicana"), celda("5. ¿Hablaba alguna lengua indígena?", "", 1.2, (("Sí", 0), ("No", 1))), celda("6. Fecha de nacimiento", "30 / 02 / 1950")],
                 [celda("7. Edad cumplida", "76 años", 0.7), celda("8. Situación conyugal", "", 2, (("Soltero", 0), ("Casado", 1), ("Unión libre", 0), ("Viudo", 0)))], [celda("9. Residencia habitual. Tipo y nombre de la vialidad, núm. exterior", "Calle Ejemplo 00", 2), celda("Localidad", "Ejemplo"), celda("Código postal", "00000", 0.6)], [celda("10. Escolaridad", "", 2.2, (("Primaria", 0), ("Secundaria", 1), ("Bachillerato", 0), ("Profesional", 0))), celda("11. Ocupación habitual", "Jubilado")])
        + bloque("DE LA DEFUNCIÓN", [celda("14. Sitio donde ocurrió la defunción", "", 2.4, (("Secretaría de Salud", 0), ("IMSS", 0), ("Unidad privada", 0), ("Hogar", 1), ("Otro lugar", 0)))], [celda("15. Domicilio donde ocurrió", "Calle Ejemplo 00", 2), celda("16. Fecha", "30/02/2026"), celda("Hora", "00:00", 0.6)], [celda("17. ¿Tuvo atención médica antes de la muerte?", "", 1, (("Sí", 1), ("No", 0))), celda("18. ¿Se practicó necropsia?", "", 1, (("Sí", 0), ("No", 1)))],
                 [celda("19. CAUSAS DE LA DEFUNCIÓN. Parte I &nbsp; a) Debido a", "Causa de ejemplo", 3), celda("Intervalo", "2 días", 0.8), celda("CIE", "", 0.5)], [celda("b) Debido a", "Causa de ejemplo", 3), celda("Intervalo", "1 mes", 0.8), celda("CIE", "", 0.5)], [celda("Parte II. Otros estados patológicos significativos", "Ninguno", 3), celda("Intervalo", "", 0.8), celda("CIE", "", 0.5)])
        + bloque("ACCIDENTES", [celda("21. Si la muerte fue accidental o violenta, especifique", "", 2.4, (("Accidente", 0), ("Homicidio", 0), ("Suicidio", 0), ("Se ignora", 0))), celda("21.2 ¿Ocurrió en el trabajo?", "", 1, (("Sí", 0), ("No", 0)))])
        + bloque("INFORMANTE", [celda("22. Nombre del informante", "Laura Ejemplo", 2), celda("23. Parentesco con el fallecido(a)", "Hija")])
        + bloque("CERTIFICANTE", [celda("24. Certificada por", "", 2, (("Médico tratante", 1), ("Médico legista", 0), ("Otro médico", 0))), celda("25. Núm. de cédula profesional", "0000000")], [celda("26. Nombre", "Médico Ejemplo", 1.6), celda("27. Teléfono", "00 0000 0000"), celda("28. Firma", _firma(96))])
        + bloque("REG. CIVIL", [celda("29. Oficialía o juzgado núm."), celda("30. Libro núm."), celda("31. Acta núm."), celda("32. Fecha de registro")])
        + "</div>"
    )


# ── Aseguradora ──────────────────────────────────────────────────────────────────────────


def _logo(nombre, color):
    return f'<div class="f" style="align-items:center;gap:9px"><svg width="40" height="40" viewBox="0 0 40 40"><path d="M20 2l16 6v12c0 10-8 16-16 18C12 36 4 30 4 20V8z" fill="{color}"/><path d="M13 20l5 6 10-12" stroke="#fff" stroke-width="4" fill="none"/></svg><div class="b" style="font-size:19px;color:{color}">{nombre}</div></div>'


def _formulario(marca, color, titulo, sub, secciones, cierre):
    cuerpo = "".join(f'<div class="b" style="background:{color};color:#fff;font-size:12px;padding:4px 9px;margin-top:11px">{t}</div>{"".join(filas)}' for t, filas in secciones)
    return _fin(
        f'<div style="position:absolute;inset:38px 46px"><div class="f" style="justify-content:space-between;align-items:center">{_logo(marca, color)}<div style="font-size:10px;text-align:right">Folio: ____________<br>Fecha: <span class="man">15 / 12 / 26</span></div></div><div class="b c" style="font-size:22px;margin-top:15px;color:{color}">{titulo}</div><div class="c" style="font-size:11px;color:#555;margin-top:3px">{sub}</div>{cuerpo}'
        f'<div style="font-size:9.5px;line-height:1.55;margin-top:13px;color:#333">{cierre}</div><div class="c" style="margin-top:14px">{_firma(180)}<div style="width:270px;margin:auto;border-top:1px solid #333;font-size:10px;padding-top:3px">Nombre y firma</div></div></div>'
    )


def _a_mano(etiqueta, valor, ancho=1.0):
    return _campo(etiqueta, valor, ancho, "man", 14, "#8f8f8f")


def _clabe_en_cuadros():
    return '<div style="padding:5px 6px"><div style="font-size:8.5px;color:#5c5c5c">CLABE interbancaria (18 dígitos)</div><div class="f">' + '<div class="man c" style="width:25px;height:26px;border:1px solid #888;font-size:14px">0</div>' * 18 + "</div></div>"


def formato_reclamacion():
    return _formulario("Aseguradora Ejemplo", "#0b4ea2", "Formato de reclamación", "Seguro de vida. Llenar con letra de molde y tinta azul", [
        ("1. Datos del asegurado", [_fila(_a_mano("Nombre completo", "Roberto Ejemplo Ficticio", 2), _a_mano("Número de póliza", "000-0000")), _fila(_a_mano("Fecha de nacimiento", "30/02/1950"), _a_mano("Fecha de fallecimiento", "30/02/2026"), _a_mano("Lugar", "Ejemplo"))]),
        ("2. Datos del beneficiario", [_fila(_a_mano("Nombre completo", "Laura Ejemplo Inventada", 2), _a_mano("Parentesco", "Hija")), _fila(_a_mano("RFC", "EEIL000000XX0"), _a_mano("Teléfono", "00 0000 0000"), _a_mano("Correo", "laura@ejemplo.mx", 1.4)), _fila(_a_mano("Domicilio", "Calle Ejemplo 00, Colonia Ejemplo", 2))]),
        ("3. Datos del siniestro", [_fila(_a_mano("Causa del fallecimiento", "Causa de ejemplo", 2), _a_mano("¿Intervino autoridad?", "No"))]),
        ("4. Forma de pago", [_fila(_a_mano("Banco", "Banco Ejemplo"), _a_mano("Titular de la cuenta", "Laura Ejemplo Inventada", 2)), _clabe_en_cuadros()]),
    ], "Declaro que la información proporcionada es verdadera y autorizo a la compañía a solicitar los documentos que considere necesarios para el trámite de esta reclamación. La entrega de este formato no implica la aceptación del pago.")


def solicitud_de_pago():
    """El mismo trámite con otro nombre: cada aseguradora le pone el suyo."""
    return _formulario("Seguros Muestra", "#7a1f3d", "Solicitud de pago por fallecimiento", "Declaración del beneficiario", [
        ("Póliza", [_fila(_a_mano("Póliza", "XX-00000"), _a_mano("Certificado", "0000"), _a_mano("Contratante", "Empresa Ejemplo", 2))]),
        ("Persona asegurada que falleció", [_fila(_a_mano("Nombre", "Roberto Ejemplo Ficticio", 2), _a_mano("Fecha del siniestro", "30/02/2026"))]),
        ("Quien solicita el pago", [_fila(_a_mano("Nombre", "Laura Ejemplo Inventada", 2), _a_mano("Parentesco", "Hija"), _a_mano("Porcentaje", "100 %")), _fila(_a_mano("Identificación", "INE"), _a_mano("Teléfono", "00 0000 0000"), _a_mano("Ocupación", "Comerciante")), _clabe_en_cuadros()]),
        ("Documentos que se anexan", ['<div style="padding:7px;line-height:1.9;font-size:11px">[<span class="man">x</span>] Acta de defunción &nbsp; [<span class="man">x</span>] Certificado de defunción &nbsp; [<span class="man">x</span>] Acta de nacimiento<br>[<span class="man">x</span>] Identificación oficial &nbsp; [<span class="man">x</span>] Carátula del estado de cuenta</div>']),
    ], "Bajo protesta de decir verdad manifiesto que los datos asentados son ciertos y solicito el pago de la suma asegurada que me corresponde como beneficiario designado.")


def solicitud_seguro():
    return _formulario("Aseguradora Ejemplo", "#0b4ea2", "Solicitud de seguro de vida individual", "Para contratar. Llenar un formato por solicitante", [
        ("Datos del solicitante", [_fila(_a_mano("Nombre completo", "Laura Ejemplo Inventada", 2), _a_mano("Fecha de nacimiento", "31/04/1978")), _fila(_a_mano("Ocupación", "Comerciante"), _a_mano("Ingreso mensual", "$ 0.00"), _a_mano("Estatura y peso", "1.60 / 60"))]),
        ("Seguro que solicita", [_fila(_a_mano("Plan", "Básico"), _a_mano("Suma asegurada", "$ 0.00"), _a_mano("Forma de pago", "Mensual"))]),
        ("Cuestionario médico", ['<div style="padding:7px;line-height:2;font-size:11px">¿Padece o ha padecido alguna enfermedad del corazón? &nbsp; Sí [ &nbsp;] &nbsp; No [<span class="man">x</span>]<br>¿Fuma? &nbsp; Sí [ &nbsp;] &nbsp; No [<span class="man">x</span>] &nbsp;&nbsp; ¿Practica algún deporte de riesgo? &nbsp; Sí [ &nbsp;] &nbsp; No [<span class="man">x</span>]</div>']),
        ("Beneficiarios que designa", [_fila(_a_mano("Nombre", "Hijo Ejemplo", 2), _a_mano("Parentesco", "Hijo"), _a_mano("Porcentaje", "100 %"))]),
    ], "El solicitante declara que ha contestado con veracidad este cuestionario, que servirá de base para la celebración del contrato de seguro.")


def poliza():
    coberturas = "".join(f'<tr><td style="padding:5px;border-bottom:1px solid #ddd">{c}</td><td style="text-align:right;border-bottom:1px solid #ddd">$ 0.00</td><td style="text-align:right;border-bottom:1px solid #ddd">$ 0.00</td></tr>' for c in ("Fallecimiento", "Muerte accidental", "Invalidez total y permanente", "Gastos funerarios"))
    return _fin(
        f'<div style="position:absolute;inset:40px 46px"><div class="f" style="justify-content:space-between">{_logo("Aseguradora Ejemplo", "#0b4ea2")}<div class="b" style="font-size:20px;text-align:right">Póliza de seguro<br><span style="font-size:13px">Vida individual</span></div></div><div style="margin-top:18px">{_fila(_campo("Póliza", "000-0000"), _campo("Vigencia desde", "01/01/2026"), _campo("Vigencia hasta", "01/01/2027"), _campo("Moneda", "NACIONAL"))}{_fila(_campo("Contratante y asegurado", _completo(ASEGURADO), 2), _campo("RFC", "EEFR000000XX0"))}</div>'
        f'<table style="width:100%;border-collapse:collapse;margin-top:20px;font-size:12px"><tr style="background:#0b4ea2;color:#fff"><th style="padding:6px;text-align:left">Coberturas amparadas</th><th>Suma asegurada</th><th>Prima</th></tr>{coberturas}</table><div class="b" style="margin-top:22px">Beneficiarios designados</div>{_fila(_campo("Nombre", _completo(BENEFICIARIA), 2), _campo("Parentesco", "HIJA"), _campo("%", "100", 0.5))}'
        '<div style="font-size:9.5px;line-height:1.6;margin-top:24px;column-count:2">Si el contenido de la póliza no concordare con la oferta, el asegurado podrá pedir la rectificación dentro de los treinta días que sigan al día en que la reciba. La compañía asegura a la persona cuyo nombre se indica en esta carátula contra los riesgos amparados, de acuerdo con las condiciones generales del contrato.</div></div>'
    )


# ── Banco ────────────────────────────────────────────────────────────────────────────────


def estado_de_cuenta():
    movimientos = "".join(f'<tr>{"".join(f"""<td style="padding:4px 6px;border-bottom:1px solid #e3e3e3">{c}</td>""" for c in m)}</tr>' for m in (("01/NOV", "SALDO INICIAL", "", "0.00"), ("03/NOV", "DEPÓSITO DE NÓMINA", "0.00", "0.00"), ("07/NOV", "PAGO DE SERVICIO", "0.00", "0.00"), ("15/NOV", "RETIRO EN CAJERO", "0.00", "0.00"), ("22/NOV", "COMPRA EN COMERCIO", "0.00", "0.00")))
    return _fin(
        f'<div style="position:absolute;left:0;right:0;top:0;height:74px;background:#c8102e;color:#fff;padding:20px 44px" class="f"><div class="b" style="font-size:27px;flex:1">◆ Banco Ejemplo</div><div style="font-size:14px;text-align:right">Estado de cuenta<br>Cuenta de débito</div></div><div style="position:absolute;inset:98px 44px 30px"><div class="f" style="gap:26px"><div style="flex:1;font-size:12.5px;line-height:1.6"><b>{_completo(BENEFICIARIA)}</b><br>CALLE EJEMPLO 00<br>COLONIA EJEMPLO, C.P. 00000<br>ESTADO EJEMPLO</div><div style="flex:1.2;border:1px solid #ccc;border-radius:8px;padding:9px 13px;line-height:1.85;font-size:12px">Periodo <b style="float:right">01/NOV/2026 - 30/NOV/2026</b><br>No. de cuenta <b style="float:right">0000000000</b><br>No. de cliente <b style="float:right">00000000</b><br>R.F.C. <b style="float:right">EEIL000000XX0</b><br>CLABE interbancaria <b style="float:right">000 000 00000000000 0</b></div></div>'
        f'<div class="b" style="background:#efefef;padding:6px 9px;margin-top:20px">Resumen de la cuenta</div><div class="f" style="gap:12px;padding:12px 0">{"".join(f"""<div class="c" style="flex:1;border:1px solid #ddd;border-radius:6px;padding:11px"><div style="font-size:10px;color:#666">{t}</div><div class="b" style="font-size:16px">$ 0.00</div></div>""" for t in ("Saldo anterior", "Depósitos", "Retiros", "Saldo final"))}</div><div class="b" style="background:#efefef;padding:6px 9px">Detalle de movimientos</div><table style="width:100%;font-size:11.5px;border-collapse:collapse"><tr class="b" style="color:#c8102e"><td style="padding:6px">Fecha</td><td>Descripción</td><td>Cargo o abono</td><td>Saldo</td></tr>{movimientos}</table>'
        '<div style="font-size:9.5px;color:#555;line-height:1.6;margin-top:22px">Incumplir tus obligaciones te puede generar comisiones. Si tienes dudas de tu estado de cuenta, acude a tu sucursal o llama al 00 0000 0000. Banco Ejemplo, S.A., Institución de Banca Múltiple.</div></div>'
    )


def caratula_de_contrato():
    """La carátula del contrato: no dice «estado de cuenta»."""
    datos = (("Nombre comercial del producto", "Cuenta Ejemplo"), ("Tipo de operación", "Depósito a la vista en moneda nacional"), ("Titular", _completo(BENEFICIARIA)), ("RFC", "EEIL000000XX0"), ("Número de cuenta", "0000000000"), ("CLABE", "000000000000000000"), ("Ganancia anual total (GAT)", "0.00 %"), ("Comisiones relevantes", "Reposición de tarjeta: $ 0.00"), ("Medios de disposición", "Tarjeta de débito, cajeros, ventanilla"), ("Medios de abono", "Transferencia, efectivo, cheque"))
    filas = "".join(f'<tr><td style="border:1px solid #9db6d6;padding:9px;width:42%;background:#eef4fb" class="b">{a}</td><td style="border:1px solid #9db6d6;padding:9px">{b}</td></tr>' for a, b in datos)
    return _fin(
        f'<div style="position:absolute;inset:44px 56px"><div class="f" style="justify-content:space-between;align-items:end;border-bottom:4px solid #1257a8;padding-bottom:11px"><div class="s b" style="font-size:28px;color:#1257a8">Banca Inventada</div><div style="font-size:11px">Sucursal 0000 Ejemplo</div></div><div class="b c" style="font-size:19px;margin:22px 0 6px">CARÁTULA DE CUENTA DE DÉBITO</div><div class="c" style="font-size:11px;margin-bottom:16px">Contrato de depósito bancario de dinero a la vista</div><table style="width:100%;border-collapse:collapse;font-size:12.5px">{filas}</table>'
        f'<div style="font-size:10px;line-height:1.7;margin-top:20px">Dudas, aclaraciones y reclamaciones: Unidad Especializada de Atención a Usuarios, 00 0000 0000. Registro de contratos de adhesión: 0000-000-000000/00-00000-0000.</div><div class="f" style="justify-content:space-around;margin-top:44px;font-size:10px"><div class="c">{_firma()}<br>Firma del cliente</div><div class="c">{_firma(130, "#222")}<br>Ejecutivo de cuenta</div></div></div>'
    )


# ── Identificaciones ─────────────────────────────────────────────────────────────────────


def _trama(a, b, base):
    return f'<div style="position:absolute;inset:0;background:repeating-linear-gradient(35deg,{a} 0 1px,transparent 1px 7px),repeating-linear-gradient(-35deg,{b} 0 1px,transparent 1px 8px),{base}"></div>'


def _ine_frente(p):
    nombre = "<br>".join((p["ap1"], p["ap2"], p["nombre"]))
    dato = lambda e, v: f'<div style="margin-bottom:6px"><div style="font-size:9.5px;color:#7a5a68">{e}</div><div class="b" style="font-size:13.5px;line-height:1.2">{v}</div></div>'
    return (
        _trama("rgba(205,110,150,.2)", "rgba(90,160,110,.18)", "linear-gradient(115deg,#fdf1f5,#eef6ee 45%,#fbeef3)")
        + f'<div style="position:absolute;left:22px;top:15px" class="f">{_escudo(46, "#8a6a78")}</div><div class="b" style="position:absolute;left:84px;top:14px;font-size:22px;color:#7b3f5c">MÉXICO</div><div class="b" style="position:absolute;left:205px;top:14px;font-size:16.5px;color:#444;line-height:1.35">INSTITUTO NACIONAL ELECTORAL<br><span style="font-size:15px;color:#7b3f5c">CREDENCIAL PARA VOTAR</span></div>'
        f'<div style="position:absolute;left:24px;top:88px">{_retrato(166, 210, p["pelo"])}</div><div style="position:absolute;left:34px;top:312px">{_firma(140, "#222")}</div><div style="position:absolute;left:212px;top:84px;width:300px">{dato("NOMBRE", nombre)}{dato("DOMICILIO", "C EJEMPLO 00<br>COL EJEMPLO 00000<br>EJEMPLO, EJEMPLO")}{dato("CLAVE DE ELECTOR", p["clave"])}'
        f'<div class="f" style="gap:22px">{dato("CURP", p["curp"])}{dato("AÑO DE REGISTRO", "0000 00")}</div><div class="f" style="gap:24px">{dato("FECHA DE NACIMIENTO", p["nac"])}{dato("SECCIÓN", "0000")}{dato("VIGENCIA", "2020 - 2030")}</div></div><div style="position:absolute;right:22px;top:92px;opacity:.55">{_retrato(76, 96, p["pelo"], "#f3e6ec")}</div><div style="position:absolute;right:24px;top:200px;font-size:9.5px;color:#7a5a68">SEXO<div class="b" style="font-size:15px;color:#222">{p["sexo"][0]}</div></div>'
    )


def _ine_reverso(p):
    lectura = "<br>".join(("IDMEX0000000000&lt;&lt;0000000000000", f"{p['curp'][4:10]}0{p['sexo'][0]}0000000MEX&lt;00&lt;&lt;00000&lt;0", f"{p['ap1']}&lt;{p['ap2']}&lt;&lt;{p['nombre']}&lt;&lt;&lt;&lt;&lt;"))
    return _trama("rgba(205,110,150,.18)", "rgba(90,160,110,.16)", "linear-gradient(70deg,#f3f6ee,#fbf0f4)") + f'<div style="position:absolute;left:24px;top:22px">{_barras(330, 48)}</div><div style="position:absolute;left:28px;top:96px">{_qr(140)}</div><div style="position:absolute;left:196px;top:96px">{_qr(140)}</div><div style="position:absolute;right:30px;top:30px">{_huella(120, 150)}</div><div style="position:absolute;right:34px;top:194px;font-size:10px" class="c">{_firma(120, "#222")}<br>SECRETARIO EJECUTIVO</div><div class="b" style="position:absolute;left:24px;bottom:22px;font:700 23px/1.35 \'OCR A Extended\',Consolas,monospace">{lectura}</div>'


_MARCA_ID = '<div class="id"><div class="marca">EJEMPLO SIN VALIDEZ</div></div>'


def ine(p):
    return _ine_frente(p) + _MARCA_ID


def ine_copia(p):
    """Las dos caras en una fotocopia: es un solo documento."""
    cara = lambda contenido, y: f'<div style="position:absolute;left:220px;top:{y}px;width:376px;height:238px;overflow:hidden;border-radius:9px;outline:1px solid #999"><div class="id" style="position:relative;width:640px;height:404px;transform:scale(.588);transform-origin:0 0">{contenido}{_MARCA_ID}</div></div>'
    return f'<div style="position:absolute;inset:0;background:#fbfbfa;filter:grayscale(1) contrast(1.35)">{cara(_ine_frente(p), 150)}{cara(_ine_reverso(p), 450)}</div><div class="man" style="position:absolute;left:210px;top:760px;font-size:17px;transform:rotate(-3deg)">Copia para trámite de seguro</div><div class="pie">Documento ficticio para pruebas. Sin validez.</div>'


def constancia_padron():
    p = ASEGURADO
    return _fin(
        f'<div style="position:absolute;inset:56px 78px"><div class="f" style="align-items:center;gap:16px;border-bottom:3px solid #b0246c;padding-bottom:13px">{_escudo(62, "#b0246c")}<div style="font-size:14px;line-height:1.5"><b>INSTITUTO NACIONAL ELECTORAL</b><br>Dirección Ejecutiva del Registro Federal de Electores<br>Vocalía en el Estado Ejemplo</div></div><div style="text-align:right;margin-top:20px;font-size:12px">Oficio INE/EJEMPLO/0000/2026<br>Ejemplo, a 30 de febrero de 2026</div><div class="b c" style="font-size:21px;letter-spacing:7px;margin:44px 0 30px">CONSTANCIA</div>'
        f'<div class="s" style="font-size:15px;line-height:2;text-align:justify">Con fundamento en las disposiciones aplicables, y a solicitud de la persona interesada, se hace constar que <b>{_completo(p)}</b>, con clave de elector <b>{p["clave"]}</b> y domicilio en la sección <b>0000</b>, se encuentra inscrito en el <b>Padrón Electoral</b> y en la Lista Nominal de Electores del Estado Ejemplo.<br><br>Se extiende la presente para los fines legales a que haya lugar.</div><div class="f" style="justify-content:space-around;align-items:center;margin-top:60px">{_sello("VOCALÍA", "#b0246c")}<div class="c" style="font-size:12px">{_firma(180)}<br>Vocal del Registro Federal de Electores</div></div></div>'
    )


def pasaporte():
    """Abierto: arriba la página de la firma, abajo la de datos."""
    p = BENEFICIARIA
    dato = lambda e, v, w="50%": f'<div style="width:{w};margin-bottom:7px"><div style="font-size:8.5px;color:#4d6b5c">{e}</div><div class="b" style="font-size:14px">{v}</div></div>'
    return (
        _trama("rgba(60,130,95,.16)", "rgba(180,130,60,.14)", "linear-gradient(#eef3ea,#e3ecdf 49%,#cfd9ca 50%,#f3f5ee 51%,#e8efe4)")
        + f'<div style="position:absolute;left:44px;right:44px;top:50px;font-size:12px;line-height:1.7;color:#33493d" class="c"><div class="b" style="font-size:17px">ESTADOS UNIDOS MEXICANOS</div><br>El Gobierno solicita a las autoridades competentes permitan al titular de este pasaporte el libre paso y le otorguen la ayuda y protección necesarias.<div style="margin-top:80px">{_firma(230, "#222")}<div style="border-top:1px solid #567;width:320px;margin:auto">Firma del titular / Signature of bearer</div></div></div>'
        f'<div style="position:absolute;left:0;right:0;top:500px;height:486px"><div class="f" style="position:absolute;left:30px;right:30px;top:15px;justify-content:space-between;color:#1f4d3a"><b style="font-size:22px">PASAPORTE</b><span style="font-size:12px;padding-top:7px">Passport / Passeport</span><b style="font-size:13px;padding-top:7px">Estados Unidos Mexicanos</b></div><div style="position:absolute;left:30px;top:62px">{_retrato(190, 244, p["pelo"], "#dfe7e2")}</div><div class="f" style="position:absolute;left:244px;right:26px;top:62px;flex-wrap:wrap">{dato("Tipo / Type", "P", "20%")}{dato("Clave del país / Code", "MEX", "38%")}{dato("Pasaporte No. / Passport No.", "X00000000", "42%")}'
        f'{dato("Apellidos / Surname", p["ap1"] + " " + p["ap2"], "100%")}{dato("Nombres / Given names", p["nombre"], "100%")}{dato("Nacionalidad / Nationality", "MEXICANA")}{dato("CURP", p["curp"])}{dato("Fecha de nacimiento", p["nac"])}{dato("Sexo / Sex", "F")}{dato("Fecha de expedición", "31/02/2022")}{dato("Fecha de caducidad", "31/02/2032")}</div><div class="b" style="position:absolute;left:26px;bottom:20px;font:700 22.5px/1.5 \'OCR A Extended\',Consolas,monospace;white-space:nowrap">P&lt;MEXEJEMPLO&lt;INVENTADA&lt;&lt;LAURA&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;<br>X000000000MEX7804310F3202310&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;</div></div>'
        + _MARCA_ID
    )


def pasaporte_cerrado():
    return f'<div style="position:absolute;inset:0;background:linear-gradient(120deg,#12382b,#0c2a20 70%,#153f31)"></div><div class="c s" style="position:absolute;inset:0;color:#c9a95a;padding-top:58px"><div style="font-size:27px;letter-spacing:1px;line-height:1.35">ESTADOS UNIDOS<br>MEXICANOS</div><div style="margin:64px 0 60px">{_escudo(230, "#c9a95a")}</div><div class="b" style="font-size:41px;letter-spacing:4px">PASAPORTE</div><svg width="58" height="36" viewBox="0 0 58 36" style="margin-top:52px" fill="none" stroke="#c9a95a" stroke-width="3"><rect x="2" y="2" width="54" height="32"/><circle cx="29" cy="18" r="8"/><path d="M2 18h19M37 18h19"/></svg><div style="font:11px Arial;margin-top:24px;opacity:.8">EJEMPLO SIN VALIDEZ</div></div>'


def licencia():
    p = ASEGURADO
    dato = lambda e, v: f'<div style="margin-bottom:7px"><div style="font-size:9.5px;color:#3c6a86">{e}</div><div class="b" style="font-size:14.5px">{v}</div></div>'
    return (
        _trama("rgba(40,120,170,.18)", "rgba(230,150,40,.16)", "linear-gradient(120deg,#e8f3fa,#fdf5e6)")
        + f'<div style="position:absolute;left:0;right:0;top:0;height:72px;background:linear-gradient(90deg,#0f5f8c,#2a8fbf);color:#fff;padding:10px 22px" class="f"><div style="flex:1"><div style="font-size:12px">GOBIERNO DEL ESTADO EJEMPLO · SECRETARÍA DE MOVILIDAD</div><div class="b" style="font-size:24px">LICENCIA PARA CONDUCIR</div></div>{_escudo(50, "#ffffff")}</div><div style="position:absolute;left:24px;top:92px">{_retrato(164, 208, p["pelo"], "#dfeaf0")}</div><div style="position:absolute;left:212px;top:90px;width:270px">{dato("NOMBRE", _completo(p))}{dato("TIPO", "A &nbsp; AUTOMOVILISTA")}{dato("NÚMERO DE LICENCIA", "X0000000")}'
        f'<div class="f" style="gap:30px">{dato("EXPEDICIÓN", "30/02/2024")}{dato("VENCIMIENTO", "30/02/2027")}</div>{dato("DONADOR DE ÓRGANOS", "SÍ")}</div><div style="position:absolute;right:24px;top:96px">{_qr(110)}</div><div style="position:absolute;left:30px;bottom:18px">{_firma(140, "#222")}</div><div class="b" style="position:absolute;right:30px;bottom:20px;font-size:62px;color:#0f5f8c">A</div>'
        + _MARCA_ID
    )


def cedula_hoja():
    p = BENEFICIARIA
    cadena = "RUpFTVBMTyBTSU4gVkFMSURFWg" * 7
    return _fin(
        f'<div style="position:absolute;inset:50px 64px"><div class="f" style="justify-content:space-between;align-items:center">{_escudo(76)}<div class="c" style="font-size:14px;line-height:1.6"><b>SECRETARÍA DE EDUCACIÓN PÚBLICA</b><br>DIRECCIÓN GENERAL DE PROFESIONES</div>{_escudo(76, "#7b1e3a")}</div><div class="c b" style="font-size:24px;margin:30px 0 6px;color:#7b1e3a">Cédula Profesional Electrónica</div><div class="c" style="font-size:12px">Número de cédula profesional: <b style="font-size:17px">0000000</b></div>'
        f'<div style="margin-top:28px">{_fila(_campo("Clave Única de Registro de Población", p["curp"], 1, "maq", 15))}{_fila(_campo("Nombre(s)", p["nombre"], 1, "maq", 15), _campo("Primer apellido", p["ap1"], 1, "maq", 15), _campo("Segundo apellido", p["ap2"], 1, "maq", 15))}{_fila(_campo("Se expide la cédula para ejercer la profesión de", "LICENCIATURA EN EJEMPLO", 1, "maq b", 16))}{_fila(_campo("Institución", "UNIVERSIDAD EJEMPLO", 2, "maq", 15), _campo("Fecha de expedición", "30/02/2010", 1, "maq", 15))}</div>'
        f'<div class="f" style="gap:20px;margin-top:38px">{_qr(170)}<div style="font-size:10px;line-height:1.6"><b>Firma electrónica avanzada del servidor público facultado</b><div class="maq" style="word-break:break-all;font-size:9.5px">{cadena}</div><br><b>Sello digital de tiempo</b><div class="maq" style="word-break:break-all;font-size:9.5px">{cadena[:110]}</div></div></div></div>'
    )


def cedula_tarjeta():
    """La tarjeta anterior: no trae el título «cédula profesional» en grande."""
    p = ASEGURADO
    return (
        _trama("rgba(120,90,40,.2)", "rgba(60,120,80,.16)", "linear-gradient(120deg,#f1ead6,#e4ecd9)")
        + f'<div class="c" style="position:absolute;left:0;right:0;top:15px;font-size:13px;line-height:1.45;color:#4a3a1a"><b>SECRETARÍA DE EDUCACIÓN PÚBLICA</b><br>DIRECCIÓN GENERAL DE PROFESIONES</div><div style="position:absolute;left:26px;top:74px;filter:grayscale(1)">{_retrato(150, 190, p["pelo"])}</div><div style="position:absolute;left:30px;top:276px" class="b">CÉDULA <span style="font-size:20px;color:#9c1c1c">0000000</span></div><div style="position:absolute;left:204px;right:26px;top:76px;font-size:12px;line-height:1.55;color:#333">EN VIRTUD DE QUE<div class="b" style="font-size:18px;margin:3px 0">{_completo(p)}</div>CUMPLIÓ CON LOS REQUISITOS EXIGIDOS POR LA LEY, SE LE EXPIDE LA PRESENTE CÉDULA'
        f'<div class="b" style="margin:7px 0;font-size:12.5px">PERSONAL CON EFECTOS DE PATENTE PARA EJERCER PROFESIONALMENTE EN EL NIVEL DE LICENCIATURA EN</div><div class="b" style="font-size:18px">EJEMPLO</div><div style="margin-top:10px">MÉXICO, D.F., A 30 DE FEBRERO DE 1985</div></div><div style="position:absolute;right:46px;bottom:16px;font-size:10px" class="c">{_firma(150, "#222")}<br>DIRECTOR GENERAL DE PROFESIONES</div><div style="position:absolute;left:36px;bottom:18px">{_firma(130, "#222")}</div>'
        + _MARCA_ID
    )


def cartilla():
    p = ASEGURADO
    dato = lambda e, v: f'<div style="border-bottom:1px solid #7f8a70;padding:7px 2px"><span style="font-size:10px;color:#4b5a3a">{e} </span><span class="man" style="font-size:15px">{v}</span></div>'
    return (
        '<div style="position:absolute;inset:0;background:linear-gradient(90deg,#dcdcc4,#e4e3cd 49%,#b9b99f 50%,#e4e3cd 51%,#dedec6)"></div>'
        f'<div class="c" style="position:absolute;left:24px;width:420px;top:26px;color:#3b4a2a"><div style="font-size:15px;line-height:1.5"><b>SECRETARÍA DE LA DEFENSA NACIONAL</b><br>SERVICIO MILITAR NACIONAL</div><div style="margin:13px 0">{_escudo(82, "#3b4a2a")}</div><div class="b" style="font-size:26px">CARTILLA DE IDENTIDAD</div><div style="font-size:15px;margin-top:9px">MATRÍCULA <b class="maq" style="font-size:20px;color:#8c1c1c">X-0000000</b></div><div class="f" style="justify-content:space-around;margin-top:22px"><div style="filter:sepia(.5)">{_retrato(150, 190, "#2b2b2b")}</div><div>{_huella(136, 168)}<div style="font-size:9.5px">HUELLA DEL PULGAR DERECHO</div></div></div></div>'
        f'<div style="position:absolute;right:30px;width:412px;top:40px">{dato("CLASE", "1950")}{dato("NOMBRE", "Roberto Ejemplo Ficticio")}{dato("FECHA DE NACIMIENTO", "30 de febrero de 1950")}{dato("NACIÓ EN", "Ejemplo, Estado Ejemplo")}{dato("HIJO DE", "Padre Ejemplo")}{dato("Y DE", "Madre Ficticia")}{dato("ESTADO CIVIL", "Soltero")}{dato("OCUPACIÓN", "Estudiante")}{dato("SABE LEER Y ESCRIBIR", "Sí")}{dato("DOMICILIO", "Calle Ejemplo 00")}<div class="f" style="margin-top:16px;align-items:center;justify-content:space-between">{_sello("JUNTA MUNICIPAL", "#36506e", 112)}<div class="c" style="font-size:10px">{_firma(150)}<br>EL PRESIDENTE DE LA JUNTA</div></div></div>'
        + _MARCA_ID
    )


# ── Papeles que no se piden ──────────────────────────────────────────────────────────────


def recibo_luz():
    barras = "".join(f'<div style="flex:1;background:#7fbf8f;height:{_azar.randint(30, 100)}%"></div>' for _ in range(12))
    return _fin(
        f'<div style="position:absolute;left:0;right:0;top:0;height:92px;background:#0a7a4b;color:#fff;padding:22px 40px"><b style="font-size:26px">Suministro Eléctrico Ejemplo</b><br>Recibo de luz</div><div style="position:absolute;inset:118px 40px 30px"><div class="f" style="gap:24px"><div style="flex:1;font-size:13px;line-height:1.65"><b>{_completo(ASEGURADO)}</b><br>CALLE EJEMPLO 00<br>COLONIA EJEMPLO, C.P. 00000<br><br>NO. DE SERVICIO: <b>000 000 000 000</b><br>TARIFA: 01 &nbsp; MEDIDOR: 000X00</div><div class="c" style="flex:.9;border:2px solid #0a7a4b;border-radius:10px;padding:16px">TOTAL A PAGAR<div class="b" style="font-size:42px">$ 0.00</div>LÍMITE DE PAGO: 30 FEB 27<br>CORTE A PARTIR: 31 FEB 27</div></div>'
        f'<table style="width:100%;margin-top:26px;border-collapse:collapse;font-size:12px"><tr style="background:#d9efe2"><th style="padding:7px">Concepto</th><th>Lectura actual</th><th>Lectura anterior</th><th>Total kWh</th></tr><tr class="c"><td style="padding:7px">Energía (kWh)</td><td>00000</td><td>00000</td><td>000</td></tr></table><div class="b" style="margin-top:28px">Consumo histórico</div><div class="f" style="height:150px;align-items:end;gap:9px;margin-top:10px;border-bottom:1px solid #333">{barras}</div><div style="margin-top:44px" class="c">{_barras(520, 64)}<br><span class="maq">00 000000000000 000000 000000000 0</span></div></div>'
    )


def curp():
    p = BENEFICIARIA
    return _fin(
        f'<div style="position:absolute;inset:50px 60px"><div class="f" style="justify-content:space-between;align-items:center;font-size:13px"><b style="font-size:18px;color:#6b1d36">GOBERNACIÓN</b><div style="text-align:right">Dirección General del Registro Nacional de Población</div></div><div class="b" style="background:#6b1d36;color:#fff;padding:10px 14px;margin-top:22px;font-size:17px">CONSTANCIA DE LA CLAVE ÚNICA DE REGISTRO DE POBLACIÓN</div><div class="f" style="gap:22px;margin-top:22px;border:1px solid #bbb;border-radius:10px;padding:20px"><div style="flex:1">Clave:<div class="b" style="font-size:27px">{p["curp"]}</div><br>Nombre<div class="b" style="font-size:17px">{_completo(p)}</div><br>Entidad de registro<div class="b" style="font-size:15px">ESTADO EJEMPLO</div></div>{_qr(150)}</div>'
        f'<div style="font-size:13px;line-height:1.8;margin-top:30px;text-align:justify">PRESENTE<br><br>El derecho a la identidad está consagrado en nuestra Constitución. Agradezco tu participación y te invito a que la uses para realizar trámites. La CURP es la llave de acceso a servicios de salud, educación y programas sociales.</div><div style="margin-top:34px;border-top:1px dashed #999;padding-top:20px">CURP Certificada: verificada con el Registro Civil</div></div>'
    )


CARTA = (816, 1056, 216)
CREDENCIAL = (640, 404, 86)

HOJAS: dict[str, Hoja] = {
    "acta_nacimiento_asegurado": Hoja("acta_nacimiento", *CARTA, acta_nacimiento(ASEGURADO)),
    "acta_nacimiento_beneficiaria": Hoja("acta_nacimiento", *CARTA, acta_nacimiento(BENEFICIARIA)),
    "acta_nacimiento_antigua": Hoja("acta_nacimiento", *CARTA, acta_nacimiento_antigua()),
    "acta_defuncion": Hoja("acta_defuncion", *CARTA, acta_defuncion()),
    "certificado_defuncion": Hoja("certificado_defuncion", *CARTA, certificado_defuncion()),
    "formato_reclamacion": Hoja("formato_reclamacion", *CARTA, formato_reclamacion()),
    "solicitud_de_pago": Hoja("formato_reclamacion", *CARTA, solicitud_de_pago()),
    "estado_de_cuenta": Hoja("caratula_bancaria", *CARTA, estado_de_cuenta()),
    "caratula_de_contrato": Hoja("caratula_bancaria", *CARTA, caratula_de_contrato()),
    "ine_asegurado": Hoja("credencial_elector", *CREDENCIAL, ine(ASEGURADO), True),
    "ine_beneficiaria": Hoja("credencial_elector", *CREDENCIAL, ine(BENEFICIARIA), True),
    "ine_copia": Hoja("credencial_elector", *CARTA, ine_copia(ASEGURADO)),
    "constancia_padron": Hoja("constancia_padron", *CARTA, constancia_padron()),
    "pasaporte": Hoja("pasaporte", 700, 986, 125, pasaporte()),
    "pasaporte_cerrado": Hoja("pasaporte", 500, 710, 88, pasaporte_cerrado(), True),
    "licencia": Hoja("licencia_conducir", *CREDENCIAL, licencia(), True),
    "cedula_hoja": Hoja("cedula_profesional", *CARTA, cedula_hoja()),
    "cedula_tarjeta": Hoja("cedula_profesional", *CREDENCIAL, cedula_tarjeta(), True),
    "cartilla": Hoja("cartilla_militar", 940, 650, 210, cartilla()),
    "recibo_luz": Hoja("otro", *CARTA, recibo_luz()),
    "curp": Hoja("otro", *CARTA, curp()),
    "poliza": Hoja("otro", *CARTA, poliza()),
    "solicitud_seguro": Hoja("otro", *CARTA, solicitud_seguro()),
    "acta_matrimonio": Hoja("otro", *CARTA, acta_matrimonio()),
}
