# clasificador-seguimiento

API que dice qué documentos hay en una foto. Alguien pone varios sobre una mesa, les toma una sola foto, y esto regresa la lista: qué es cada uno y en qué parte de la foto está. No extrae datos ni dice de quién es cada documento.

Está hecha con FastAPI y usa Gemini por Vertex AI.

## Qué reconoce

- Acta de nacimiento
- Acta de defunción
- Certificado de defunción
- Formato de reclamación
- Carátula bancaria
- Identificación oficial: credencial de elector, constancia de inscripción al padrón electoral, pasaporte, licencia de conducir, cédula profesional y cartilla militar
- Otro documento: cualquier papel que no sea de los anteriores

Los tipos y sus descripciones están en `TIPOS`, en [clasificador.py](clasificador.py). Si confunde dos documentos, lo primero que hay que revisar es cómo están descritos ahí.

## Instalar

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
copy .env.example .env
```

En `.env` van la ruta a la credencial de Google, el número del proyecto y `API_KEY`, la llave de acceso de la API: la inventas tú, y ahí mismo dice cómo crear una.

## Correr la API

```powershell
.venv\Scripts\uvicorn app:app --reload --port 8109
```

En <http://127.0.0.1:8109/docs> se puede probar desde el navegador: primero «Authorize», con la `API_KEY` del `.env`. Si al `.env` le falta algo, no arranca y el último renglón dice qué.

- **`GET /health`** contesta `{"status": "ok"}` si el servidor está en línea. No pide llave ni llama a Google.
- **`POST /clasifica`** pide la llave en la cabecera `X-API-Key` y recibe la foto en el campo `foto` de un formulario (`multipart/form-data`). Puede ser JPG, PNG, WEBP o HEIC, de hasta 25 MB. Tarda unos segundos.

```powershell
curl.exe -H "X-API-Key: LA_LLAVE" -F "foto=@mesa1.jpg" http://127.0.0.1:8109/clasifica
```

```json
{
  "documentos": [
    {
      "tipo": "acta_nacimiento",
      "nombre": "Acta de nacimiento",
      "leyenda": "Acta de Nacimiento",
      "se_lee": true,
      "confirmar": false,
      "caja": {"ymin": 75, "xmin": 14, "ymax": 560, "xmax": 311}
    }
  ]
}
```

- `confirmar`: el tipo es una suposición, porque el documento está borroso, porque no se ve su título o porque el título dice otra cosa. Lo indicado es que alguien lo revise o pedir otra foto.
- `caja`: en qué parte de la foto está, de 0 a 1000 a lo alto (`ymin`, `ymax`) y a lo ancho (`xmin`, `xmax`).

Cuando no se puede, la respuesta trae el motivo en `detail`:

| Código | Qué pasó |
|---|---|
| 400 | El archivo no es una foto que se pueda abrir, o tiene demasiados megapíxeles |
| 401 | Falta la llave o no es válida |
| 413 | La foto pesa más de 25 MB |
| 422 | No llegó la foto en el campo `foto` |
| 502 | Falló el servicio de Google; el detalle queda en el log del servidor |

Con el comando de arriba solo la alcanza esta misma computadora. En un servidor va con `--host 0.0.0.0`, sin `--reload` y con su propia `API_KEY`.

## Medir qué tan bien reconoce

Esta prueba no necesita que la API esté corriendo.

1. Pon las fotos en `muestras/` (JPG, PNG, WEBP o HEIC).
2. Para que compare, escribe en `muestras/esperado.txt` qué trae cada una:

   ```
   mesa1.jpg = acta de nacimiento, INE, certificado de defunción, formato de reclamación
   mesa2.jpg = acta de defunción, pasaporte, pasaporte, otro
   ```

3. Corre la prueba:

   ```powershell
   .venv\Scripts\python probar_fotos.py
   ```

Para cada foto dice qué encontró, qué faltó y qué sobró. En `resultados/` deja la foto con los recuadros dibujados. Con `--modelo` se prueba otro modelo.

**«CONFIRMAR»** es el `confirmar` de la API: el tipo es una suposición.

## Fotos sintéticas

Mientras no hay fotos reales, se pueden generar unas de prueba. Hace falta tener Edge o Chrome.

```powershell
.venv\Scripts\python sinteticas\generar.py
.venv\Scripts\python probar_fotos.py muestras\sinteticas
```

Son 12 fotos de una mesa con varios documentos: completos, girados, encimados, cortados, con mala luz y con papeles que se parecen a los que se piden. Los datos, los bancos y las aseguradoras son inventados, y cada hoja dice que es un ejemplo sin validez. Las hojas están en [hojas.py](sinteticas/hojas.py) y las fotos se arman en [generar.py](sinteticas/generar.py).

Sirven para avanzar y para notar si un cambio empeora algo. No dicen qué tan bien reconoce documentos reales.

## Lo que se sabe que falla

- El modelo no contesta idéntico cada vez: para comparar dos versiones hay que correr la prueba varias veces.
- A veces toma una solicitud de seguro por un formato de reclamación, aunque pide confirmarlo.
- Con muchos documentos en la misma foto (siete), a veces confunde un acta de nacimiento con una de defunción, sin avisar. Con cuatro no se ha visto.

## Este repositorio es público

`muestras/`, `resultados/`, `.env` y cualquier imagen o PDF están en `.gitignore`. Las fotos de documentos y las credenciales nunca se suben.
