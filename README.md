# Talonic: empresas sintéticas

Diez empresas ficticias para medir Talonic: cada una trae las exportaciones y documentos de sus sistemas (`DATOS`), la verdad de lo que pasó (`_CONTROL/verdad`), trampas y preguntas con respuesta exacta. Todas las empresas, personas y datos son inventados.

**Dashboard del proyecto:** https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x (qué tiene cada empresa, de qué sistemas salen los datos y ejemplos de documentos).

## Cómo navegarlo

- `EMPRESAS/NN Nombre - País/DATOS/`: los documentos tal como salen de cada sistema (correos, facturas, PDF escaneados, exportaciones de ERP…), una carpeta por sistema.
- `EMPRESAS/NN Nombre - País/_CONTROL/ficha.md`: quién es la empresa y qué hay en sus carpetas.
- `EMPRESAS/NN Nombre - País/_CONTROL/trampas_*.md` y `preguntas_y_respuestas.md`: los errores escondidos en los datos y las respuestas exactas.
- `EMPRESAS/NN Nombre - País/_CONTROL/verdad/`: lo que pasó en realidad, en CSV (el README de esa carpeta explica cada tabla).

| | Empresa | País | Estado |
|---|---|---|---|
| 01 | Brote Sur Comunicación S.R.L. | Argentina | Terminada (referencia) |
| 02 | Kleinert & Vogt Präzisionsteile GmbH | Alemania | Terminada |
| 03 | Tulpwerk Software B.V. | Países Bajos | Terminada |
| 04 | Delorme & Vasseur Conseil | Francia | Terminada |
| 05 | Wisłotrans Logistyka Sp. z o.o. | Polonia | Terminada |
| 06 | Construtora Serra do Ipê Ltda. | Brasil | Terminada |
| 07 | Medivalle Forniture Medicali S.r.l. | Italia | Terminada |
| 08 | Calderbrook Lettings & Estates Ltd | Reino Unido | Terminada |
| 09 | Lindqvist Nordic Group AB | Suecia + DE, ES, UK | Terminada |
| 10 | Almacenes Garbí Distribución S.L. | España | Terminada |

## Cómo se trabaja

- `PLAYBOOK.md`: reglas comunes para generar una empresa.
- `briefs/NN.md`: lo propio de cada empresa.
- Una sesión por empresa, cada una en su rama `empresa-NN`, ya juntadas en `main`. Cada sesión toca solo su carpeta, sus generadores y `talonic-dashboard/trees/NN.py`, así las ramas se juntan sin conflictos.

## Estructura

```
EMPRESAS/
  NN Nombre - País/          DATOS (documentos) y _CONTROL (verdad, trampas y respuestas)
  _COMUN/generadores/        verdad_NN_*.py, datos_NN_*.py, paquetes dNN/, comun.py, docs.py
  _COMUN/                    organigramas de las 10 empresas
talonic-dashboard/           dashboard del proyecto; trees/NN.py define el árbol de cada empresa
```

## Regenerar

```bash
pip install -r requirements.txt
python3 EMPRESAS/_COMUN/generadores/verdad_01_brote_sur.py
python3 EMPRESAS/_COMUN/generadores/datos_01_brote_sur.py --clean
# igual para 02-10: verdad_NN_<slug>.py y datos_NN_<slug>.py --clean
python3 talonic-dashboard/_build_archivos.py
```

Todo es determinista: dos corridas dan exactamente los mismos archivos.
