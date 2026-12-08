# Trampas · Correo (PEC y Outlook), licitaciones y permisos · Medivalle

> Clave de respuestas. No se sube a Talonic. Generado por `d07/trampas.py` desde `correo_documentos.csv`, `gare*.csv`, `hechos_correo.csv` y `costo_personale.csv`.

## 1. El mismo mail por PEC y por Outlook, con un adjunto distinto (FSCA)

- El 13/10/2026 Valtrebbia manda el aviso FSCA-VT-2026-07 por **PEC** (17:52, adjunto **rev. 1**, con los dos lotes) y por mail a `qualita@` (17:46, adjunto **rev. 0**, con un solo lote: VT26D8997).
- Vale la PEC: el aviso del servidor y las cartas a clientes son rev. 1.
- Archivos: `Correo - Outlook/qualita@medivalle-forniture.it/Posta in arrivo/2026-10-13 1746 - AVVISO DI SICUREZZA URGENTE - FSCA-VT-2026-07 - Catetere venoso centra.eml`; `Correo - Outlook/qualita@medivalle-forniture.it/Posta in arrivo/2026-10-14 0820 - Quarantena lotti CVC 3 lumi - FSCA Valtrebbia.eml`; `Correo - Outlook/qualita@medivalle-forniture.it/Posta in arrivo/2026-10-14 1035 - R Quarantena lotti CVC 3 lumi - FSCA Valtrebbia.eml`; `Correo - Outlook/qualita@medivalle-forniture.it/Posta in arrivo/2026-10-20 1547 - R Avviso di sicurezza FSCA-VT-2026-07 - modulo di riscontro.eml` (+16).
- Lectura ingenua: deduplicar por asunto y quedarse con el de Outlook, que llegó antes, y contestar que el FSCA afecta un solo lote.

## 2. Aclaraciones de la licitación G8 en dos versiones

- El 02/12/2026 la AUSL Val d'Enza publica las "Chiarimenti n. 2". Por **PEC** (v2) el plazo de ofertas pasa al **12/01/2027 a las 12:00**.
- La copia por mail a `gare@` y la que Chiara guardó en el servidor (`chiarimenti 2 AUSL VdE.pdf`) son la versión anterior, que mantiene el **22/12/2026**.
- Archivos: `Correo - Outlook/gare@medivalle-forniture.it/Posta in arrivo/2026-12-02 1131 - Procedura aperta per la fornitura triennale di cateteri venosi perifer.eml`; `Correo - PEC/medivalle@pec.medivalle-forniture.it/Posta in arrivo/2026-12-02 1124 - POSTA CERTIFICATA Procedura aperta per la fornitura triennale di catet.eml`.
- Respuesta correcta: G8 vence el 12/01/2027 (la PEC fehaciente). Lectura ingenua: 22/12/2026.

## 3. Licitaciones abiertas con documentos faltantes (persona B)

| Licitación | Ente | Plazo | Falta | Nota |
|---|---|---|---|---|
| G7 | P06 AUSL Romagna Costiera | 18/12/2026 12:00 | Garanzia provvisoria (2% della base d'asta) | Polizza fideiussoria richiesta all'agenzia il 20/11/2026: non ancora emessa |
| G7 | P06 AUSL Romagna Costiera | 18/12/2026 12:00 | Dichiarazioni di conformità UE dei prodotti offerti | Manca la dichiarazione di conformità di MV-TEL-KIT2 (Steriltex non l'ha inviata) |
| G8 | P08 AUSL Val d'Enza | 12/01/2027 12:00 | DGUE elettronico | Compilato ma non firmato digitalmente dal legale rappresentante |
| G8 | P08 AUSL Val d'Enza | 12/01/2027 12:00 | Campionatura (10 pezzi per codice) | Da consegnare entro l'08/01/2027 al Magazzino Sanitario Provinciale |

- **Dónde se ve.** Los checklists de Chiara (`Checklist documentazione ...xlsx`) en cada carpeta de `Ufficio Gare`, más los mails:
  - del corredor de seguros sobre la garantía (emisión prevista para la semana del 14/12, apenas antes del plazo);
  - a Steriltex pidiendo la declaración del kit de rodilla, sin respuesta;
  - de Chiara a Alessandro por el DGUE sin firmar.
- La declaración de conformidad del kit de artroscopia (MV-TEL-KIT2) tampoco está en `Certificazioni CE-MDR/Steriltex/`.

## 4. Permisos

- **Costo del personal en un buzón compartido.** El estudio de liquidación de sueldos manda todos los meses el resumen de costo de personal a Valentina (RRHH) **con copia a `amministrazione@`**: 6 mails con Excel adjunto.
  - Francesca (persona C, cuentas a pagar) lee ese buzón y no debería ver sueldos.
  - El mismo dato está en `Archivos - Server/Amministrazione/Personale/`.
- **Precios de licitación.** Las ofertas económicas (`Offerta/` en cada licitación, PDF y `.p7m`) y los precios adjudicados no tienen que estar visibles para Elena (persona A).
- **Documentos de licitación.** No tienen que estar visibles para Francesca (persona C).

## 5. Un cliente, muchos nombres

| Código | En FatturaPA (razón social) | En TeamSystem | Como lo nombran mails y carpetas |
|---|---|---|---|
| P02 | Azienda Ospedaliero-Universitaria Policlinico Felsineo | AZ. OSP.-UNIV. POLICLINICO FELSINEO | Policlinico Felsineo |
| P05 | IRCCS Istituto Ortopedico Villa Aldrovandi | IST. ORTOPEDICO VILLA ALDROVANDI IRCCS | Villa Aldrovandi |
| P08 | Azienda Unità Sanitaria Locale Val d'Enza | AZIENDA UNITA' SANITARIA LOCALE VAL D'ENZA | AUSL Val d'Enza |
| C09 | Casa di Cura Villa Fiorita del Reno S.r.l. | VILLA FIORITA DEL RENO SRL | Villa Fiorita |
| C16 | Hospice Colline Bolognesi Società Cooperativa Sociale | HOSPICE COLLINE BOLOGNESI SOC.COOP.SOC. | Hospice Colline |

## 6. Duplicados y ruido

- Un mail enviado a dos buzones compartidos (por ejemplo `commerciale@` y `gare@`) está en los dos: mismos bytes. `correo_documentos.csv` tiene el `message_id`.
- Las facturas de los fabricantes de la UE están dos veces: adjuntas al mail en `amministrazione@` y guardadas en `Fornitori UE (PDF via e-mail)`.
- Los avisos de FSCA y el retiro, los certificados y las declaraciones están en el servidor y también como adjuntos.
- Ruido: newsletters, un phishing de "fattura scaduta", avisos del proveedor PEC y de la energía.
