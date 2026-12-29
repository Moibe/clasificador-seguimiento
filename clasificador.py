"""Qué documentos hay en una foto.

Quien hace el trámite pone sus documentos sobre una mesa y les toma UNA foto. Aquí
se le manda esa foto a Gemini (Vertex AI) y regresa la lista: un elemento por cada
documento que se ve, con su tipo y el recuadro donde está.

No se usa un clasificador de Document AI porque le pone una sola etiqueta a todo el
archivo, y aquí vienen varios documentos en la misma imagen.

Las etiquetas y sus descripciones (`TIPOS`) SON el clasificador: si confunde dos
documentos, lo primero que hay que revisar es cómo están descritos.
"""
import base64
import io
import json
import os
import threading
import time
import unicodedata
from pathlib import Path
from typing import Any, NamedTuple

import httpx
from dotenv import load_dotenv
from google.auth import default
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

load_dotenv()
register_heif_opener()  # las fotos de iPhone llegan en HEIC

# Los nombres de modelo caducan rápido, por eso se puede cambiar desde el .env.
MODELO = os.getenv("GEMINI_MODELO", "gemini-3.5-flash-lite")
REGION = os.getenv("GEMINI_REGION", "global")

LADO_MAXIMO = 2400
# Lo que mandan los celulares y WhatsApp. Pillow abre muchos más, pero algunos echan mano de otros
# programas (un EPS se abre con Ghostscript) y aquí llegan archivos de cualquiera.
FORMATOS = ("JPEG", "PNG", "WEBP", "HEIF")
TIMEOUT_S = 60
# Entre un intento y otro, cuando Google está saturado o falla la red.
PAUSAS_REINTENTO_S = (1.0, 3.0)
# Holgado a propósito: el modelo razona antes de contestar y eso cuenta contra el tope.
MAX_TOKENS_SALIDA = 8192


class Tipo(NamedTuple):
    nombre: str
    descripcion: str
    # Pedazos de palabra, sin acentos, de los que su letrero trae al menos uno (ver `_documento`).
    # Vacío si no hay uno seguro: el letrero de una carátula suele ser solo el nombre del banco.
    letrero: tuple[str, ...] = ()


OTRO = "otro"

TIPOS: dict[str, Tipo] = {
    "acta_nacimiento": Tipo(
        "Acta de nacimiento",
        "Acta del Registro Civil que certifica un nacimiento. Se titula ACTA DE NACIMIENTO y trae los datos de la "
        "persona registrada y los de sus padres. Puede ser el formato actual impreso o uno antiguo, a máquina o a mano.",
        ("nacimiento", "registrad"),
    ),
    "acta_defuncion": Tipo(
        "Acta de defunción",
        "Acta del Registro Civil que certifica una muerte. Se titula ACTA DE DEFUNCIÓN y se parece mucho a un acta de "
        "nacimiento, pero trae los datos de la persona fallecida y los de la defunción. Puede mencionar el número del "
        "certificado de defunción o al médico que lo firmó, y sigue siendo el acta.",
        ("defuncion", "fallec", "finad"),
    ),
    "certificado_defuncion": Tipo(
        "Certificado de defunción",
        "Formato de la Secretaría de Salud que llena el médico que certifica la muerte. Se titula CERTIFICADO DE "
        "DEFUNCIÓN y es una hoja con muchas casillas y secciones numeradas: del fallecido, de la defunción, las causas "
        "y el médico que certifica. No lo emite el Registro Civil.",
        ("defuncion", "fallec"),
    ),
    "formato_reclamacion": Tipo(
        "Formato de reclamación",
        "Formulario de una aseguradora con el que el beneficiario pide que le paguen un seguro o un apoyo porque el "
        "asegurado falleció: habla de reclamación, de siniestro o de solicitud de pago. No lo son los demás papeles del "
        "seguro, como la póliza o los que se firman al contratarlo.",
        ("reclam", "siniestro", "pago", "fallec"),
    ),
    "caratula_bancaria": Tipo(
        "Carátula bancaria",
        "Carátula del estado de cuenta o del contrato de una cuenta de banco. Lleva el nombre o logotipo del banco, el "
        "titular, el número de cuenta y la CLABE interbancaria de 18 dígitos. No lo son los demás papeles del banco, "
        "como la tarjeta, el comprobante de una transferencia o un contrato de crédito.",
    ),
    "credencial_elector": Tipo(
        "Credencial de elector (INE/IFE)",
        "Tarjeta del Instituto Nacional Electoral (INE) o del antiguo IFE. Dice CREDENCIAL PARA VOTAR y trae la "
        "fotografía, la clave de elector y la CURP; en el reverso, tres renglones de lectura mecánica que empiezan con "
        "IDMEX.",
        ("votar", "elector"),
    ),
    "constancia_padron": Tipo(
        "Constancia de inscripción al padrón electoral",
        "Hoja de papel, no tarjeta, en la que el INE hace constar que una persona está inscrita en el padrón electoral.",
        ("constancia", "padron", "elector"),
    ),
    "pasaporte": Tipo(
        "Pasaporte",
        "Pasaporte de cualquier país, cerrado o abierto en la hoja de datos. Dice PASAPORTE o PASSPORT; la hoja de "
        "datos trae la fotografía y dos renglones de lectura mecánica que empiezan con la letra P.",
        ("pasaport", "passport"),
    ),
    "licencia_conducir": Tipo(
        "Licencia de conducir",
        "Tarjeta de un gobierno estatal o federal que autoriza a manejar. Dice LICENCIA DE CONDUCIR o LICENCIA PARA "
        "CONDUCIR y trae la fotografía, el tipo de licencia y su vigencia.",
        ("licencia", "conducir", "manejar"),
    ),
    "cedula_profesional": Tipo(
        "Cédula profesional",
        "Documento de la Dirección General de Profesiones de la SEP que autoriza a ejercer una profesión, en tarjeta o "
        "en hoja impresa. Dice CÉDULA PROFESIONAL y trae el número de cédula y la profesión.",
        ("cedula", "profesion"),
    ),
    "cartilla_militar": Tipo(
        "Cartilla militar",
        "Cartilla de identidad del Servicio Militar Nacional, de la Secretaría de la Defensa Nacional. Trae la "
        "fotografía, la matrícula y la huella.",
        ("cartilla", "militar", "defensa"),
    ),
    # Sin una salida para lo desconocido, el modelo mete todo a la fuerza en algún tipo real. Los
    # ejemplos son los papeles que más se confunden con los que se piden.
    OTRO: Tipo(
        "Otro documento",
        "Cualquier otro papel, aunque se parezca a uno de los anteriores o lo emita la misma institución. Por ejemplo: "
        "póliza o solicitud de seguro, tarjeta de banco, acta de matrimonio, CURP, recibo de luz.",
    ),
}

_ESQUEMA = {
    "type": "OBJECT",
    "properties": {
        "documentos": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "box_2d": {"type": "ARRAY", "items": {"type": "INTEGER"}, "minItems": 4, "maxItems": 4},
                    "se_lee": {"type": "BOOLEAN"},
                    "leyenda": {"type": "STRING"},
                    "tipo": {"type": "STRING", "enum": list(TIPOS)},
                },
                "required": ["box_2d", "se_lee", "leyenda", "tipo"],
                # Contesta en este orden: primero si se lee, luego qué dice y al final qué es. Sin la
                # primera pregunta, en una foto borrosa inventaba el título que esperaba encontrar.
                "propertyOrdering": ["box_2d", "se_lee", "leyenda", "tipo"],
            },
        }
    },
    "required": ["documentos"],
}


class ErrorClasificar(Exception):
    """No se pudo clasificar la foto; `str(exc)` dice por qué."""


class FotoInvalida(ErrorClasificar):
    """El problema es la foto y no el servicio: hay que mandar otra."""


def armar_prompt() -> str:
    tipos = "\n".join(f"- {clave}: {t.nombre}. {t.descripcion}" for clave, t in TIPOS.items())
    return f"""Esta es una foto de uno o varios documentos, casi siempre puestos sobre una mesa. Haz la lista de los documentos que se ven y di de qué tipo es cada uno.

Reglas:
- Un elemento por cada documento físico. Si hay dos del mismo tipo, por ejemplo dos actas de nacimiento, son dos elementos.
- El frente y el reverso de una misma identificación en la misma hoja son un solo documento. Las hojas engrapadas de un mismo documento también.
- Una fotocopia o una impresión cuenta igual que el original.
- Incluye también los que están girados, de cabeza, encimados o cortados por la orilla.
- No incluyas lo que no es un documento: la mesa, plumas, manos, fólderes vacíos.
- Decide cada uno por lo que se ve en él, no por los que lo acompañan, y no agregues un documento solo porque suele venir con los otros.
- Si un documento no es de ninguno de los tipos, es «otro», aunque trate del mismo tema o lo emita la misma institución que uno de ellos.
- Si no hay ningún documento, deja la lista vacía.

De cada documento:
- box_2d: el recuadro que lo encierra completo, [ymin, xmin, ymax, xmax] de 0 a 1000.
- se_lee: si en la foto se alcanzan a leer las palabras impresas en ese documento. Falso si está borroso, aunque se adivine qué es.
- leyenda: el título o letrero impreso que dice qué documento es, copiado solo si de verdad se lee en la foto. Si está borroso, tapado o cortado, déjala vacía: no la completes con lo que debería decir. Nunca pongas nombres, números ni otros datos de la persona.
- tipo: uno de los de abajo.

Tipos:
{tipos}"""


# Abrir una foto de celular ocupa de 150 a 300 MB por un momento: si llegan muchas juntas, hacen fila.
_fila = threading.BoundedSemaphore(2)


def enderezar(contenido: bytes) -> bytes:
    """La foto derecha, en JPEG y sin pasarse de `LADO_MAXIMO`: así es como se manda.

    El celular suele guardar la foto de lado y anotar aparte cómo girarla (EXIF). Gemini
    no aplica ese giro: lee bien los documentos, pero los recuadros salen en otro lado.
    """
    with _fila:
        try:
            with Image.open(io.BytesIO(contenido), formats=FORMATOS) as original:
                original.draft("RGB", (LADO_MAXIMO, LADO_MAXIMO))  # un JPEG enorme se abre ya reducido
                ImageOps.exif_transpose(original, in_place=True)
                foto = original.convert("RGB")
        except Image.DecompressionBombError as exc:
            raise FotoInvalida("La foto tiene demasiados megapíxeles. Hay que mandarla más chica.") from exc
        except Exception as exc:  # con un archivo roto, Pillow lanza casi cualquier error
            raise FotoInvalida("El archivo no es una foto que se pueda abrir. Puede ser JPG, PNG, WEBP o HEIC.") from exc
        foto.thumbnail((LADO_MAXIMO, LADO_MAXIMO))
        salida = io.BytesIO()
        foto.save(salida, "JPEG", quality=90)
    return salida.getvalue()


# Uno solo para todas las fotos: abrir una conexión por llamada cuesta cerca de un segundo.
_cliente = httpx.Client(timeout=TIMEOUT_S)
_credencial = None
# Renovar la credencial no aguanta dos hilos a la vez: el segundo se lleva un token vacío.
_candado = threading.Lock()


def _del_entorno(variable: str) -> str:
    valor = os.getenv(variable, "").strip()
    if not valor:
        # Se exige en vez de seguir: sin ella, google-auth usa la sesión de `gcloud` de la
        # laptop y todo parece funcionar, hasta que se corre en un servidor.
        raise ErrorClasificar(f"falta {variable} en el .env")
    return valor


def revisar_configuracion() -> None:
    """`ErrorClasificar` si al .env le falta algo. No llama a Google: no dice si la credencial sirve."""
    _del_entorno("GOOGLE_PROJECT_ID")
    if not Path(_del_entorno("GOOGLE_APPLICATION_CREDENTIALS")).is_file():
        raise ErrorClasificar("GOOGLE_APPLICATION_CREDENTIALS, en el .env, no apunta a un archivo que exista")


def _token() -> str:
    global _credencial
    _del_entorno("GOOGLE_APPLICATION_CREDENTIALS")
    with _candado:
        try:
            if _credencial is None:
                _credencial, _ = default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
            if not _credencial.valid:
                _credencial.refresh(Request())
        except GoogleAuthError as exc:
            raise ErrorClasificar(f"no se pudo entrar a Google con la credencial ({exc})") from exc
        return _credencial.token


def _preguntar(cuerpo: dict[str, Any], modelo: str) -> dict[str, Any]:
    proyecto = _del_entorno("GOOGLE_PROJECT_ID")
    host = "aiplatform.googleapis.com" if REGION == "global" else f"{REGION}-aiplatform.googleapis.com"
    url = f"https://{host}/v1/projects/{proyecto}/locations/{REGION}/publishers/google/models/{modelo}:generateContent"
    # La cuenta de servicio puede ser de otro proyecto: esta cabecera dice en cuál se usa y se cobra.
    cabeceras = {"Authorization": f"Bearer {_token()}", "x-goog-user-project": proyecto}

    for pausa in (*PAUSAS_REINTENTO_S, None):
        try:
            r = _cliente.post(url, headers=cabeceras, json=cuerpo)
        except httpx.HTTPError as exc:
            error = f"no se pudo llamar a Gemini ({type(exc).__name__})"
        else:
            if r.status_code == 200:
                return r.json()
            error = f"Gemini respondió {r.status_code}: {' '.join(r.text.split())[:300]}"
            if r.status_code not in (429, 500, 503):
                break
        if pausa is not None:
            time.sleep(pausa)
    raise ErrorClasificar(error)


def _caja(valor: Any) -> dict[str, int] | None:
    """El recuadro, o `None` si no es uno posible: el documento cuenta igual, solo que no se dibuja."""
    if not isinstance(valor, list) or len(valor) != 4 or not all(isinstance(v, int) for v in valor):
        return None
    ymin, xmin, ymax, xmax = (min(max(v, 0), 1000) for v in valor)
    if ymin >= ymax or xmin >= xmax:
        return None
    return {"ymin": ymin, "xmin": xmin, "ymax": ymax, "xmax": xmax}


def sin_acentos(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()


def _documento(d: dict[str, Any]) -> dict[str, Any]:
    leyenda = " ".join(d["leyenda"].split())
    # Lo que leyó tiene que respaldar lo que contestó. Sin esto se equivocaba sin avisar: un acta de
    # nacimiento cortada donde va el título la daba por una de defunción, y una «Solicitud de seguro
    # de vida» por un formato de reclamación.
    letrero = TIPOS[d["tipo"]].letrero
    respaldado = bool(leyenda) and (not letrero or any(p in sin_acentos(leyenda) for p in letrero))
    return {
        "tipo": d["tipo"],
        "nombre": TIPOS[d["tipo"]].nombre,
        "se_lee": d["se_lee"],
        "leyenda": leyenda,
        "confirmar": not d["se_lee"] or not respaldado,
        "caja": _caja(d["box_2d"]),
    }


def _leer(respuesta: dict[str, Any]) -> list[dict[str, Any]]:
    candidato = (respuesta.get("candidates") or [{}])[0]
    fin = candidato.get("finishReason")
    if fin != "STOP":
        raise ErrorClasificar(f"Gemini no terminó de contestar ({fin or 'sin respuesta'})")
    partes = (candidato.get("content") or {}).get("parts") or []
    texto = "".join(p.get("text", "") for p in partes if not p.get("thought"))
    try:
        return [_documento(d) for d in json.loads(texto)["documentos"]]
    except (ValueError, KeyError, TypeError) as exc:
        raise ErrorClasificar("Gemini contestó algo que no se pudo leer") from exc


def clasificar(contenido: bytes, modelo: str = MODELO) -> dict[str, Any]:
    """Los documentos que se ven en la foto. Si no se pudo, `FotoInvalida` o `ErrorClasificar`.

    `{"documentos": [{"tipo", "nombre", "se_lee", "leyenda", "confirmar", "caja"}], "modelo", "tokens"}`.
    Con `confirmar`, el tipo es una suposición: alguien tiene que revisarlo o hay que pedir otra foto.
    `caja` son `ymin`, `xmin`, `ymax` y `xmax`, de 0 a 1000, sobre la foto que devuelve `enderezar`.
    """
    foto = base64.b64encode(enderezar(contenido)).decode("ascii")
    respuesta = _preguntar(
        {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"inlineData": {"mimeType": "image/jpeg", "data": foto}}, {"text": armar_prompt()}],
                }
            ],
            "generationConfig": {
                "temperature": 0,
                "maxOutputTokens": MAX_TOKENS_SALIDA,
                "responseMimeType": "application/json",
                "responseSchema": _ESQUEMA,
            },
        },
        modelo,
    )
    uso = respuesta.get("usageMetadata") or {}
    return {
        "documentos": _leer(respuesta),
        "modelo": modelo,
        "tokens": {
            "entrada": uso.get("promptTokenCount", 0),
            "salida": uso.get("candidatesTokenCount", 0) + uso.get("thoughtsTokenCount", 0),
        },
    }
