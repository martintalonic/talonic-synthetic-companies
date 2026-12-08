# Brote Sur — trampas y datos del plan extendido (ficha §11)

Generado por `d01/ext_run.py`. Los documentos salen de `d01/ext_contab.py`, `ext_rrhh.py`, `ext_admin.py`, `ext_politicas.py` y `ext_com.py`; la verdad nueva, de `d01/ext_data.py` (tablas `expensas.csv`, `luz.csv`, `caja_chica.csv`, `bienes_de_uso.csv`, `art_cuotas.csv`, `vacaciones.csv`, `licencias_medicas.csv`, `ganancias_4ta.csv` y `extendido_documentos.csv`, con una fila por archivo).

## 1. Figma cobrado dos veces en la tarjeta (septiembre 2026)

- **Dónde se ve:** `Administración/Tarjeta/` (resumen de septiembre 2026): «FIGMA MONTHLY USD 75,00» el 08/09 y otra vez el 09/09. Está también en el aviso del resumen en Gmail (saldo a pagar) y en el asiento «Resumen tarjeta corporativa septiembre 2026» del Libro Diario de Colppy (cuenta 5.1.2.05).
- **La trampa:** es la misma suscripción mensual facturada dos veces. Nadie la desconoció ante el banco (la Política de gastos v2, punto 8.3, da 30 días) y se pagó con el débito del 10/10/2026. Importe pagado de más: **$ 155.181,98** (USD 75).
- **Lectura ingenua:** tomar todos los consumos de software como suscripciones normales del mes.

## 2. La luz de la oficina sigue a nombre del locador

- **Dónde se ve:** `Administración/Servicios/Luz/` (12 facturas B bimestrales de Electro Metropolitana Distribuidora S.A., titular **BENEGAS RAUL HERNAN**, cliente 3-0417-2281-6). Se debitan de la cuenta corriente de Brote Sur (Libro Diario, cuenta 5.1.2.16 «Energía eléctrica»).
- **La trampa:** el contrato de locación (cláusula «Expensas, servicios e impuestos») obliga a la locataria a pasar los servicios a su nombre dentro de los 30 días; nunca se hizo. Por eso las facturas **no están en Mis Comprobantes Recibidos ni en Colppy - Compras**, y el IVA que contienen no se computa como crédito fiscal.
- **Cifras:** 11 facturas debitadas hasta el 30/11/2026 por $ 6.262.303,24 (IVA contenido no computable $ 1.261.967,47); en 2025, $ 2.826.244,82. La de noviembre 2026 vence en diciembre.
- **Lectura ingenua:** buscar la luz en Mis Comprobantes y concluir que la agencia no paga electricidad, o creer que el gasto tiene crédito fiscal.

## 3. Cronograma de vacaciones 2025 con los días de Ignacio Vera mal cargados

- **Dónde se ve:** `Administración/RRHH/Vacaciones/Cronograma vacaciones 2025.xlsx` dice **14 días**; la notificación firmada (`Notificaciones/2025/`) dice **21 días**, del 02/02/2026 al 22/02/2026.
- **Respuesta correcta:** 21 días. Ingresó el 02/03/2020: al 31/12/2025 tiene 5 años de antigüedad, y la LCT (art. 150) da 21 días de 5 a 10 años. El cronograma copió los 14 días de 2024.
- **Lectura ingenua:** tomar la planilla como fuente de verdad.

## 4. Alta de proveedor en Norte Grande con la dirección vieja

- **Dónde se ve:** `Contratos/Clientes/Distribuidora Norte Grande/Alta proveedor/Ficha alta proveedor Norte Grande.pdf` (27/08/2025) informa como domicilio fiscal **Thames 1820, 3° B - Ciudad Autónoma de Buenos Aires (C1414)**.
- **La trampa:** es la sede anterior. Desde febrero de 2024 la sede es Gorriti 4870, 2° piso (nota marginal del contrato social, constancia de inscripción ARCA, constancia de CUIT y todas las facturas). Julieta completó la ficha con un modelo viejo; los otros cuatro formularios están bien.
- **Lectura ingenua:** tomar cualquier formulario como dato maestro de la agencia.

## 5. Datos para validar (no son trampas)

- **Expensas (UF 6, coeficiente 8,42 %):** 23 liquidaciones (ene-2025 a nov-2026); Brote Sur paga solo las ordinarias por transferencia desde el banco: $ 2.825.781,64 en 2025 y $ 6.096.439,64 en total. Las extraordinarias (impermeabilización 2025 y pintura 2026, $ 5.203.560,00 para la UF 6) las paga el propietario. En 2025-08 se pagó al 2° vencimiento con un recargo de $ 7.456,61.
- **Caja chica:** fondo fijo $ 185.000 hasta 2025 y $ 300.000 desde el 05/01/2026; 128 comprobantes (fotos y escaneos en `Caja chica/aaaa-mm`), rendidos el último día hábil de cada mes y repuestos desde el banco el mismo día: $ 1.320.470,00 en 2025 y $ 1.613.750,00 en 2026. Vales sin comprobante: CC-0050 (2025-10, $ 8.600,00), CC-0094 (2026-06, $ 13.300,00).
- **ART:** la cuota es el código 312 del F.931 de cada período (1,80 % de la masa salarial de los empleados y 2,50 % de la del pasante). Cuotas de los períodos 2025: $ 6.046.366,17. El seguro de vida obligatorio es el código 028.
- **Ganancias 4ta 2025:** en los 11 F.1357 el impuesto determinado es igual a lo retenido en los recibos (saldo cero); solo Carolina Méndez, Julieta Sosa y Rocío Benítez tuvieron retenciones. Las deducciones de los F.572 web (prepaga, alquiler, seguro de vida, honorarios médicos) explican por qué el resto no tributa.
- **Bienes de uso:** el registro suma $ 21.430.000 de valor de origen (16.450.000 en equipos y 4.980.000 en muebles), amortización acumulada al 31/12/2024 $ 14.164.000, amortización 2025 $ 3.788.000 y valor residual al 31/12/2025 $ 3.478.000, igual que el Anexo I. Sin altas desde 2023; las 13 facturas de compra son de 2019 a 2023.
- **EECC 2024 firmados:** cifras 2024 iguales a las comparativas de los EECC 2025; comparativos 2023 del papel de trabajo del estudio. Informe del auditor del 04/04/2025 y legalización del CPCECABA del 10/04/2025.
- **EECC 2025 (después del plan extendido):** las expensas, la luz y la caja chica entraron en los libros, así que cambiaron el resultado 2025 y el impuesto a las ganancias: resultado antes de impuesto $ 53.419.968,23, impuesto $ 13.354.992,06, ganancia neta $ 40.064.976,17, activo $ 216.262.490,43, patrimonio neto $ 157.840.612,52. La columna 2024 no cambió.
