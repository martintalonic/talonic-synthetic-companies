# Manual común para generar una empresa sintética

Este manual lo lee cada sesión que genera una empresa (02 a 10). Las reglas salen de lo que aprendimos con **01 Brote Sur**, que está terminada y es la referencia. Leé también tu brief (`briefs/NN.md`).

## 1. Para qué sirve

Talonic se conecta a los sistemas de una empresa (correo, carpetas, ERP, contabilidad, facturación electrónica, CRM, reuniones) y responde preguntas sobre sus datos. Para medirlo armamos 10 empresas ficticias, cada una con:

- **DATOS**: lo que Talonic ingiere. Son exportaciones y documentos tal como los entregaría cada sistema real, con sus campos, sus IDs y sus defectos.
- **La verdad** (`_CONTROL/verdad`): tablas con lo que pasó de verdad, de donde salen todos los documentos.
- **Trampas y preguntas**: inconsistencias puestas a propósito y preguntas con su respuesta exacta, para puntuar a Talonic y compararlo con Copilot o ChatGPT.

Fecha límite: **viernes 11 de diciembre de 2026**. Alcance de esta tanda: **liviano** (ver §3).

## 2. Qué leer antes de empezar

1. Tu brief: `briefs/NN.md`.
2. La empresa de referencia, en este orden:
   - `EMPRESAS/01 Brote Sur Comunicacion - Argentina/_CONTROL/ficha.md`: la estructura de ficha a copiar (§1 a §10).
   - `.../01 .../_CONTROL/verdad/README.md`: cómo se documentan las tablas de la verdad.
   - `.../01 .../_CONTROL/trampas_clientes.md` y `trampas_gmail_meet.md`: cómo se documentan las trampas y las preguntas.
   - El código: `EMPRESAS/_COMUN/generadores/verdad_01_brote_sur.py`, `datos_01_brote_sur.py` y el paquete `d01/`. Para documentos sirven de ejemplo `d01/contratos.py`, `d01/propuestas.py`, `d01/arca.py`, `d01/correo*.py` y `d01/meet*.py`.
3. Los helpers compartidos (no los edites): `_COMUN/generadores/comun.py` (fechas, feriados, CUIT/VAT/IBAN con dígito verificador, CSV/JSON) y `_COMUN/generadores/docs.py` (`xlsx`, `docx`, `build_pdf`, `scan`, `eml_bytes`, `vtt`, `fname`, zips normalizados).
4. Tu organigrama ya existe: `NN .../_CONTROL/organigrama_y_personas.md` y `verdad/organigrama.csv`. Usá esas personas: nombres, cargos y quién reporta a quién.
5. El plan de carpetas que muestra hoy el dashboard: `talonic-dashboard/_build_archivos.py`, diccionario `PLANS["NN"]`. Es un borrador: mejoralo.

## 3. Alcance liviano

- **Período**: junio a noviembre de 2026 (6 meses). La exportación se hace el **7 de diciembre de 2026**.
- Lo que viene de antes existe si sigue vigente en el período: saldos de apertura al 31 de mayo de 2026, contratos firmados antes, clientes y proveedores dados de alta antes, facturas viejas todavía impagas.
- **Todos los sistemas y tipos de documento de la ficha**, con el mismo realismo que 01. Lo que se achica es el período, no la variedad ni la calidad.
- Volumen orientativo: **800 a 1.500 archivos** (tu brief puede ajustar) más las exportaciones de sistemas.
- **Una sola ronda de muestras** para aprobar antes de la corrida completa (§5, paso 3).
- Si sobra tiempo, se extiende después (más meses, más volumen). Escribí el código para que el período sea un parámetro.

## 4. Dónde va cada cosa

```
EMPRESAS/
  NN Nombre - País/
    DATOS/                      lo que se carga en Talonic (no se sube a git: se regenera)
      <Tipo - Sistema>/...      p. ej. "CRM - HubSpot", "Facturacion - KSeF", "Correo - Outlook"
    _CONTROL/                   nunca se carga en Talonic
      ficha.md                  en inglés
      organigrama_y_personas.md ya existe
      verdad/                   CSV/JSON + README.md, en inglés
      trampas_<tema>.md         en castellano
      preguntas_y_respuestas.md en castellano
      resultados/               vacío (para la medición)
  _COMUN/generadores/
    verdad_NN_<slug>.py         genera _CONTROL/verdad
    datos_NN_<slug>.py          runner: genera DATOS (con --clean borra y regenera todo)
    dNN/                        tu paquete (base.py + un módulo por sistema o familia de documentos)
talonic-dashboard/trees/NN.py   tu árbol de carpetas para el dashboard
MUESTRAS/NN/                    muestras para aprobar (no se sube a git)
```

Los nombres de carpeta de primer nivel dentro de DATOS siguen el patrón de 01 y 02: `Tipo - Sistema` (`Correo - Gmail`, `Archivos - SharePoint`, `Contabilidad - Exact Online`). Por dentro, cada sistema usa sus propios nombres y su idioma.

## 5. Flujo de trabajo

1. **Ficha** (`_CONTROL/ficha.md`, inglés). Seguí las secciones §1 a §10 de 01: de un vistazo, qué hace, clientes, proveedores, sistemas y qué entrega cada uno, quién hace qué, la historia del período, volúmenes, qué prueba en Talonic, puntos abiertos. Todos los números tienen que salir después iguales de la verdad. Commit y push.
2. **Verdad** (`verdad_NN_<slug>.py` → `_CONTROL/verdad/`). Solo biblioteca estándar más `comun.py`. Semilla fija. Tablas maestras (empresa, clientes, proveedores, productos o servicios, empleados), transacciones del período, saldos, eventos (`eventos.csv`: la historia y las trampas) y un `_resumen.json` con los totales clave. `README.md` con cada tabla, sus columnas y las respuestas clave. Commit y push.
3. **Muestras**: una de cada tipo de documento y de cada exportación, generadas con el código definitivo en `MUESTRAS/NN/`. Mostráselas al usuario (con la herramienta para enviar archivos si la tenés, y una lista corta de qué es cada una) y **esperá su aprobación antes de la corrida completa**. Mientras espera, avanzá con lo que no depende de eso: exportaciones CSV, chequeos de la verdad, borrador de trampas.
4. **Corrida completa** (`datos_NN_<slug>.py --clean`). Tiene que ser determinista: dos corridas seguidas dan el mismo md5 en todos los archivos. Que tarde menos de unos 5 minutos.
5. **Trampas y preguntas** (castellano): ver §7.
6. **Dashboard**: `talonic-dashboard/trees/NN.py` (ver §8). Corré `python3 talonic-dashboard/_build_archivos.py` y verificá que no falle.
7. **Verificación final** (§9) y un informe corto al usuario.

Hacé commit y push seguido, como mínimo al terminar cada paso, a tu rama (`empresa-NN`). Mensajes de commit en inglés, cortos.

## 6. Reglas de realismo (obligatorias: las pidió el usuario)

- **Largo y complejidad reales.** Un contrato tiene todas sus cláusulas y anexos y ocupa las páginas que ocuparía de verdad. Una factura tiene todos los datos que exige la ley de ese país. Una propuesta tiene todas sus secciones, un acta tiene su orden del día y un email se lee como uno de verdad, con firma, cita del mensaje anterior y adjuntos. Nada de lorem ipsum, contratos de un párrafo ni plantillas que se repiten idénticas.
- **Cada importe y cada fecha salen de la verdad.** Si un documento difiere de la verdad, es una trampa y queda registrada (§7). No hay diferencias accidentales.
- **Idioma y formato locales.** Cada documento va en el idioma de quien lo escribe y con los formatos de su país: fechas, separador decimal, moneda, direcciones, códigos postales y números de IVA o de identificación fiscal con dígito verificador válido. IBAN válidos (`comun.py` tiene helpers).
- **Formatos de sistema fieles.** Las exportaciones usan los nombres de campo, IDs, codificación y separador del sistema real. La factura electrónica va con su estructura real (UBL/CII, FatturaPA, KSeF FA(3), NF-e, Verifactu con QR, etc.): estructuralmente correcta aunque no la validemos contra el esquema oficial.
- **Terceros ficticios.** Clientes, proveedores, personas, bancos locales y dominios son inventados. Las plataformas reales (HubSpot, Stripe, Exact, SAP, Gmail…) aparecen solo como nombre del sistema. Ninguna dirección de correo en el dominio de una empresa real. Para personas físicas se aceptan direcciones personales `@gmail.com` (u otro proveedor masivo).
- **Nombres de archivo desprolijos**, como en la vida real: cada remitente con su convención, versiones (`v2`, `final`, `FINAL corregido`), fechas en distintos formatos, escaneos con nombre genérico. La correspondencia exacta archivo ↔ registro vive en la verdad (`*_documentos.csv`).
- **Ruido.** Spam, newsletters, notificaciones automáticas, archivos irrelevantes, duplicados (el mismo email en dos buzones, el mismo PDF en dos carpetas), borradores y versiones viejas. En 01 fue alrededor del 10% del correo.
- **Escaneos** con `docs.scan`: torcidos, con ruido y, si corresponde, sellos o firmas a mano.
- **Personas coherentes.** Cada persona escribe con su tono y desde su rol. Nadie ve lo que no le corresponde (sueldos, márgenes), salvo una trampa de permisos registrada.

## 7. Trampas y preguntas

- **Trampas** (`_CONTROL/trampas_<tema>.md`, castellano): entre 15 y 30 inconsistencias puestas a propósito, pensadas para la prueba de tu empresa (ver brief). Ejemplos: el mismo cliente con IDs distintos en cada sistema, un precio facturado distinto del contrato, un cobro sin factura, un acuerdo que solo existe en un email o en un chat, un documento vencido, un duplicado. Cada una queda en la verdad (`eventos.csv` o una tabla `hechos_*.csv`). En el `.md` va qué es, en qué archivos se ve, cuál es la respuesta correcta y qué respondería una lectura ingenua.
- **Preguntas** (`_CONTROL/preguntas_y_respuestas.md`, castellano): entre 15 y 25 preguntas con respuesta exacta (importes, fechas, listas de IDs) y la ruta a la evidencia. Incluí la pregunta de ejemplo del dashboard (está en tu brief). Mezclá dificultades: búsqueda directa, sumas, cruce entre sistemas, cambios en el tiempo y permisos.
- Que nada en DATOS delate una trampa (en 01 tuvimos que sacar frases de una reunión que la revelaban).

## 8. El árbol del dashboard (`talonic-dashboard/trees/NN.py`)

Se ejecuta con `D`, `F`, `P`, `control`, `stub_control` y `re` ya definidos (ver el docstring de `_build_archivos.py` y los árboles de 01 y 02 como ejemplo). Tiene que definir:

- `TREE`: la lista de nodos de primer nivel (`DATOS` y `_CONTROL`). Cada archivo real tiene que quedar cubierto por exactamente una entrada `F(..., rx=...)`; si no, el script falla y te dice cuál. Lo que todavía no existe se marca con `P(...)`.
- `DRAFT = False` cuando la empresa está generada.
- `FICHA = {"founded": ..., "rev": ..., "cust": ..., "supp": ..., "period": ..., "gen": ...}` con los datos de la tarjeta, que tienen que coincidir con la ficha y la verdad. Cada valor es un texto igual en los dos idiomas (`"2011"`) o un dict `{"es": "≈ EUR 9 M", "en": "≈ EUR 9M"}`. Mirá la ficha de 01 y 02 en el array `C` de `index.html`: `rev` es la facturación anual, `period` el período generado (`{"es": "Jun – nov 2026", "en": "Jun – Nov 2026"}`) y `gen` los archivos generados (`{"es": "1.240 archivos", "en": "1,240 files"}`).

No edites `_build_archivos.py`, `index.html` ni `archivos.js`. El dashboard lo publico yo, centralmente, después de juntar las ramas.

## 9. Verificación antes de dar por terminada la empresa

- Dos corridas completas con `--clean`: el md5 de todos los archivos es idéntico.
- Todos los archivos de cada `*_documentos.csv` existen, y todo archivo de DATOS que corresponde a un registro está en alguna tabla.
- Los totales del `_resumen.json` coinciden con los de las exportaciones (ventas, cobros, saldos).
- Las respuestas de `preguntas_y_respuestas.md` se recalculan desde la verdad con un script, no a mano.
- `_build_archivos.py` corre sin errores con tu `trees/NN.py`.
- Abrí y mirá con tus propios ojos al menos un archivo de cada tipo (renderizá los PDF a imagen).

## 10. Límites

- Tocás solo: `EMPRESAS/NN .../`, `EMPRESAS/_COMUN/generadores/{verdad_NN_*.py, datos_NN_*.py, dNN/}`, `talonic-dashboard/trees/NN.py` y `MUESTRAS/NN/`.
- No edites `comun.py`, `docs.py`, `d01/`, `kv02/` (salvo la sesión 02), ni nada de otra empresa. Si te falta un helper, copialo y adaptalo dentro de tu `dNN/`. Si creés que un helper compartido tiene un error, contalo en tu informe final.
- Bibliotecas: reportlab, openpyxl, python-docx, Pillow y lxml, más la biblioteca estándar (`pip install -r requirements.txt` si faltan). Si necesitás otra, preguntá.
- **Fuentes en PDF**: `docs.build_pdf` usa las 14 fuentes estándar (cp1252) y `docs.safe` les saca los acentos a las letras que no entran (ł, ś, ż, ą, ę, ő, č…). Para polaco, checo, húngaro o cualquier texto fuera de cp1252, registrá fuentes TTF en tu `dNN/` (DejaVu, Liberation o Noto en `/usr/share/fonts/truetype/`; `d01/slides.py` tiene un ejemplo) y no pases el texto por `safe`. Un PDF polaco sin sus letras es un error de realismo.
- Nada de fechas o timestamps del reloj real: todo sale de la verdad o de la semilla.
- No subas DATOS ni MUESTRAS a git (están en `.gitignore`): se regeneran con el código.
- No crees pull requests salvo que el usuario lo pida.

## 11. Cómo hablar con el usuario

- En castellano rioplatense (vos), corto y concreto. El usuario es Martin.
- Pedile aprobación solo para las muestras. Todo lo demás lo resolvés con este manual, tu brief y la empresa 01; si una decisión no está cubierta, elegí lo más realista y anotalo en «Open points» de la ficha.
- Al terminar: qué se generó (archivos por sistema), cómo lo verificaste, qué quedó pendiente y en qué rama está.
