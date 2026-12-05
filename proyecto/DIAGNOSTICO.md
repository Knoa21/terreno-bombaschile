# Diagnóstico de informes (03-12-2026)

Versión editable original: Claude Doc "Diagnóstico de informes de puesta en marcha e inspección" (cuenta de Benjamín).

## Resumen
- **Copia a mano → errores.** En los 2 trabajos con planilla e informe (Pozo D y Pozo B) hay datos distintos entre ambos.
- **Falta la presión de descarga**: sin ella no se verifica el punto de operación (Q y H).
- **No se calculan desbalances.** Pozo A: desbalance de corriente 9,2 % (> 5 %) sin comentar.
- **Campos vacíos sin aviso**: Pozo A sin caudal ni coordenadas; Pozo B sin método de aforo.
- **El informe no muestra los datos**: sin gráfico de nivel, sin tabla de cumplimiento.

## Material revisado (guardado fuera de este repositorio)
| Trabajo | Fecha | Planilla Excel | Planilla PDF | Informe Word/PDF |
| --- | --- | --- | --- | --- |
| Pozo A | 24-11-2026 | Sí | No | No |
| Pozo B | 23-10-2026 | Sí | Sí | Sí (27-10-2026) |
| Pozo C | 21-10-2026 | Sí | Sí | No |
| Pozo D | 01-10-2026 | No (dentro del informe) | Sí | Sí |

## Inconsistencias encontradas
| Trabajo | Dónde | Qué pasa |
| --- | --- | --- |
| Pozo B | Conclusión | "se estabiliza a los 5,69 m"; la planilla termina en 6,69 m |
| Pozo B | Word vs PDF | término 26-oct en Word; 23-oct en PDF y planilla |
| Pozo B | Objetivo (Word) | menciona un medidor de caudal que el pozo no tiene (texto copiado de otro informe) |
| Pozo B | Prueba | nivel sube y baja por ajuste de válvula; no se anotó caudal por lectura |
| Pozo D | Planilla vs informe | cable 3x90 mm² vs 3x95 mm²; razón social del cliente escrita distinto en planilla e informe |
| Pozo C | Prueba | duración 55 min, última lectura a los 50 min; recuperación a 3,25 m sobre el estático (3,45 m) |
| Todas | Unidades | "30,5 A", "30.7", "390,5v", "INF", "Infinito", "∞" |
| Todas | Teléfono / nombres de archivo | 3 formatos de teléfono; nombres de archivo sin convención |

## Datos que faltaban (ya incorporados en planilla v2 y app)
Presión de descarga, caudal por lectura, frecuencia VDF, kW y factor de potencia, voltaje del megger y aislación en MΩ, N° de serie de bomba y motor, profundidad de la bomba, método de aforo, sentido de giro, válvula de retención, protección por nivel, aspecto del agua, quién recibe por el cliente, fotos con descripción.

## Chequeos aplicados a los 4 pozos
| Indicador | Criterio | Pozo A | Pozo B | Pozo C | Pozo D |
| --- | --- | --- | --- | --- | --- |
| Desbalance de voltaje | < 2 % | 1,3 % | 0,5 % | 0,5 % | 0,1 % |
| Desbalance de corriente | < 5 % | **9,2 %** | 5,0 % | 1,1 % | 1,3 % |
| Corriente máx / nominal | ≤ 100 % | 99 % | 82 % | 96 % | 92 % (47 Hz) |
| Relé térmico vs In/√3 | 95–105 % | 54 / 54,1 A | 9,5 / 10,5 A | 18,2 / 18,5 A | VDF |
| Abatimiento | – | 12,1 m | 3,2 m | 22,6 m | 14,9 m |
| Caudal específico | – | sin caudal | 8,5 L/s/m | 0,9 L/s/m | 7,9 L/s/m |
| Sumergencia aprox. | ≥ 5 m | 44,6 m | 29,3 m | 34,0 m | 49,9 m |

## Respuestas de Benjamín
- Presión: generalmente no hay manómetro, pero se podría medir → campo opcional.
- Criterios: usar los teóricos propuestos.
- Planilla: se usará en celular (terreno) y notebook.
- Pozo A: informe aún no terminado.
