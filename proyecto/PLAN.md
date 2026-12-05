# Plan del proyecto

1. **Diagnóstico** ✅ – ver `DIAGNOSTICO.md`.
2. **Captura de datos en terreno** ✅ – planilla Excel v2 (`planilla/`) y app web offline (`app/`, `docs/`). La app es la herramienta principal; el Excel queda de respaldo.
3. **Diseño del informe PDF** ⏳ – formato con la imagen de Bombas Chile según el manual de marca de esta carpeta: logo de la primera página (`logo_bch_azul.png`), azul `#003F94`, azul marino `#0C1A48`, crema `#F5F4ED`.
4. **Generador automático** ⏳ – lee el `.zip` de la app y produce el PDF.

## Estructura acordada del informe (paso 3)
Mismo formato para puesta en marcha e inspección; solo cambia el título (`datos.tipo`). Primero el resultado, después el detalle.
1. Portada (automática): tipo de informe, cliente, pozo, ubicación, coordenadas UTM WGS84 + huso, fecha, N° de informe.
2. Resumen de resultados (automático): cuadro de cumplimiento con semáforo (Cumple / Observación / No cumple) y estado general.
3. Objetivo del trabajo: frase tipo según `objetivo` (Instalación nueva, Reemplazo de motor, Inspección eléctrica, etc.), editable.
4. Antecedentes del equipo (automático): bomba, motor, columna, cables, tablero, variador, con N° de serie.
5. Bitácora de trabajos: tabla fecha / actividad.
6. Mediciones eléctricas (automático): voltajes, corrientes, aislación en MΩ con voltaje de prueba ("> 2.000 MΩ" si llegó a la escala), protecciones.
7. Prueba de bombeo (automático): datos del pozo, gráfico de descenso y recuperación (eje Y invertido), abatimiento, caudal específico, sumergencia.
8. Observaciones y recomendaciones: texto + sugerencias automáticas cuando un chequeo sale fuera de rango (ej. desbalance de corriente → rotar conexiones).
9. Conclusión y firma: responsable técnico (ej. "Benjamín Flández J., Subgerente de Ingeniería, Bombas Chile SpA") y recepción del cliente.
10. Anexos: registro fotográfico (2 fotos por fila con "Figura N. descripción") y planilla de datos de terreno.
Para inspección se agrega **Hallazgos** (hallazgo, prioridad, acción) y la prueba de bombeo es opcional.
Pie de página actual de la empresa: "Bombas Chile – Captación, Depuración y Distribución de Aguas. Camino Público San Pedro 9610 - Pudahuel - Santiago – Chile – Fono: +562 28988350 – www.bombaschile.cl – Página N de M". Encabezado de páginas interiores: Pozo y Nombre del Cliente.
Nombre de archivo: `AAAAMMDD - PUESTA EN MARCHA|INSPECCION - CLIENTE - POZO.pdf` (la app ya lo propone).
Los informes reales de referencia se guardan fuera de este repositorio.

## Ideas pendientes / por decidir
- Dónde se genera el PDF: script Python en la oficina (más simple) o dentro de la app/web (sin instalar nada).
- Envío automático del paquete a la oficina (hoy: el técnico comparte el .zip por WhatsApp/correo).
- Primer caso de prueba del generador: el informe de ejemplo que trae la app (datos ficticios, desbalance de corriente 9,2 %).
