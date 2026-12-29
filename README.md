# clasificador-seguimiento

Dice qué documentos hay en una foto. Alguien pone varios sobre una mesa, les toma una sola foto, y esto regresa la lista: qué es cada uno y en qué parte de la foto está. Usa Gemini por Vertex AI.

Por ahora es una prueba desde la terminal. No extrae datos ni dice de quién es cada documento.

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

En `.env` van la ruta a la credencial de Google y el número del proyecto.

## Probar con fotos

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

**«No se lee bien: confirmar»** quiere decir que el documento está borroso y el tipo es una suposición. Lo indicado es pedir otra foto.

## Este repositorio es público

`muestras/`, `resultados/`, `.env` y cualquier imagen o PDF están en `.gitignore`. Las fotos de documentos y las credenciales nunca se suben.
