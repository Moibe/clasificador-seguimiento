"""La API: se le manda una foto y contesta qué documentos hay en ella.

    uvicorn app:app --reload --port 8109

En /docs se puede probar desde el navegador.
"""
import logging
import secrets
import time
from typing import Annotated, Literal

from fastapi import FastAPI, File, HTTPException, Request, Security, UploadFile
from fastapi.responses import JSONResponse
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field

import clasificador as cl

LIMITE_MB = 25

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
# httpx anota la dirección completa de cada llamada, y ahí va el número del proyecto de Google.
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger(__name__)

# Sin su configuración fallaría con todas las fotos y /health diría que está bien: mejor que no arranque.
cl.revisar_configuracion()
# Se exige siempre, también en la laptop: así no puede quedar abierta en un servidor por un descuido.
LLAVE = cl.del_entorno("API_KEY").encode()
# Lo que se ve sin llave. Todo lo demás la pide, incluido lo que se agregue después.
SIN_LLAVE = {"/health", "/docs", "/openapi.json"}

app = FastAPI(
    title="Clasificador de documentos",
    description="Dice qué documentos hay en una foto de varios puestos sobre una mesa. No extrae sus datos.",
    # Que la llave puesta en «Authorize» sobreviva a recargar /docs.
    swagger_ui_parameters={"persistAuthorization": True},
)


@app.middleware("http")
async def pedir_llave(peticion: Request, seguir):
    """Aquí y no en el endpoint, porque FastAPI recibe el archivo completo antes de llegar a él."""
    if peticion.url.path not in SIN_LLAVE:
        # En bytes: con texto, `compare_digest` truena si alguien manda un acento.
        if not secrets.compare_digest(peticion.headers.get("x-api-key", "").encode(), LLAVE):
            detalle = (
                "Falta la llave de acceso o no es válida. Va en la cabecera X-API-Key; "
                "en /docs se pone con el botón «Authorize», arriba a la derecha."
            )
            return JSONResponse({"detail": detalle}, 401)
    return await seguir(peticion)


class Caja(BaseModel):
    """Las orillas del documento, de 0 a 1000: 0 es arriba o a la izquierda de la foto y 1000, abajo o a la derecha."""

    ymin: int
    xmin: int
    ymax: int
    xmax: int


class Documento(BaseModel):
    tipo: str = Field(
        description="Clave del tipo de documento. `otro` es uno que no es de los demás.",
        json_schema_extra={"enum": list(cl.TIPOS)},
    )
    nombre: str = Field(description="El tipo, escrito para mostrarlo.")
    leyenda: str = Field(description="El título que se leyó en el documento, o vacío si no se alcanza a leer.")
    se_lee: bool = Field(description="Falso si el documento está borroso.")
    confirmar: bool = Field(
        description="Verdadero si el tipo es una suposición, porque el documento está borroso, no se ve su título o el "
        "título dice otra cosa. Alguien tiene que revisarlo, o hay que pedir otra foto."
    )
    caja: Caja | None = Field(description="En qué parte de la foto está, o nulo si no se supo.")


class Respuesta(BaseModel):
    documentos: list[Documento] = Field(description="Uno por cada documento que se ve. Vacía si no hay ninguno.")


class Salud(BaseModel):
    status: Literal["ok"] = "ok"


# Va aquí y no en el modelo porque ahí pydantic le pone los campos en orden alfabético.
EJEMPLO = {
    "documentos": [
        {
            "tipo": "acta_nacimiento",
            "nombre": "Acta de nacimiento",
            "leyenda": "ACTA DE NACIMIENTO",
            "se_lee": True,
            "confirmar": False,
            "caja": {"ymin": 60, "xmin": 45, "ymax": 710, "xmax": 420},
        },
        {
            "tipo": "credencial_elector",
            "nombre": "Credencial de elector (INE/IFE)",
            "leyenda": "",
            "se_lee": False,
            "confirmar": True,
            "caja": {"ymin": 640, "xmin": 560, "ymax": 880, "xmax": 905},
        },
    ]
}


# Sin `async` a propósito: espera a Google varios segundos, y así FastAPI la corre en su propio hilo.
@app.post(
    "/clasifica",
    tags=["Clasificador"],
    summary="Qué documentos hay en una foto",
    # Solo para que /docs muestre «Authorize»: quien la revisa es `pedir_llave`.
    dependencies=[Security(APIKeyHeader(name="X-API-Key", auto_error=False))],
    responses={
        200: {"description": "Los documentos que se ven.", "content": {"application/json": {"example": EJEMPLO}}},
        400: {"description": "El archivo no es una foto que se pueda abrir, o tiene demasiados megapíxeles."},
        401: {"description": "Falta la llave de acceso o no es válida. Va en la cabecera `X-API-Key`."},
        413: {"description": f"La foto pesa más de {LIMITE_MB} MB."},
        422: {"description": "No llegó la foto: va en el campo `foto` de un formulario (`multipart/form-data`)."},
        502: {"description": "Falló el servicio de Google que lee la foto."},
    },
)
def clasifica(foto: Annotated[UploadFile, File(description=f"JPG, PNG, WEBP o HEIC, de hasta {LIMITE_MB} MB.")]) -> Respuesta:
    """Regresa un elemento por cada documento físico: si hay dos actas de nacimiento, son dos. Tarda unos segundos."""
    if (foto.size or 0) > LIMITE_MB * 1024 * 1024:
        raise HTTPException(413, f"La foto pesa más de {LIMITE_MB} MB.")
    inicio = time.perf_counter()
    try:
        resultado = cl.clasificar(foto.file.read())
    except cl.FotoInvalida as exc:
        raise HTTPException(400, str(exc)) from exc
    except cl.ErrorClasificar as exc:
        # El detalle trae lo que contestó Google, con el número del proyecto: se queda en el log.
        log.error("No se pudo clasificar: %s", exc)
        raise HTTPException(502, "No se pudo clasificar la foto porque falló el servicio de Google.") from exc
    documentos, tokens = resultado["documentos"], resultado["tokens"]
    log.info(
        "%d documentos, %d por confirmar, en %.1f s (%d tokens de entrada y %d de salida)",
        len(documentos), sum(d["confirmar"] for d in documentos), time.perf_counter() - inicio, tokens["entrada"], tokens["salida"],
    )
    return Respuesta.model_validate(resultado)


# Esta sí con `async`: contesta aunque todos los hilos estén ocupados con fotos.
@app.get("/health", tags=["Utilidad"], summary="Health check")
async def health() -> Salud:
    """Dice si el servidor está en línea. No llama a Google."""
    return Salud()
