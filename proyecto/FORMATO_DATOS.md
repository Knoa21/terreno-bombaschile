# Formato del paquete que exporta la app (`bch-terreno/1`)

Archivo: `AAAAMMDD - PUESTA EN MARCHA - CLIENTE - POZO.zip`
```
datos.json
fotos/01 - Placa de la bomba.jpg
fotos/02 - Placa del motor.jpg
...
```

## datos.json
```jsonc
{
  "formato": "bch-terreno/1",
  "generado": "2026-12-03T15:31:00.000Z",
  "informe": {
    "id": "…", "creado": "…", "actualizado": "…",
    "datos": { "tipo": "INFORME DE PUESTA EN MARCHA", "fecha": "2026-11-24", "cliente": "…", "v12": "390,5", … },
    "prueba":   [ { "t": 0, "n": "", "q": "", "p": "" }, { "t": 1, "n": "11,11", "q": "", "p": "" }, … ],
    "recup":    [ { "t": 0, "n": "" }, … ],
    "bitacora": [ { "f": "2026-11-24", "a": "texto" } ],
    "hallazgos":[ { "h": "hallazgo", "p": "Alta|Media|Baja", "a": "acción" } ],
    "fotos":    [ { "id": "…", "desc": "Placa de la bomba", "sug": true } ],
    "crono": { "start": 1764770000000, "stop": null }, "cronoRec": { … }
  },
  "fotos": [ { "n": 1, "descripcion": "Placa de la bomba", "archivo": "fotos/01 - Placa de la bomba.jpg" }, … ],
  "resultados": {
    "estado": "CONFORME | CONFORME CON OBSERVACIONES | NO CONFORME | INCOMPLETO: faltan N datos",
    "nivel_dinamico_final": 13.41, "abatimiento": 12.11, "caudal_final": null, "caudal_especifico": null,
    "chequeos": [ { "indicador": "Desbalance de corriente", "valor": 0.0917, "texto": "9,2 %", "criterio": "< 5 % (Franklin / KSB)", "estado": "Observación", "comentario": "Rotar conexiones…" } ],
    "faltantes": [ "Voltaje de prueba del megger" ]
  }
}
```
Notas:
- Los valores de `datos` son **texto tal como lo escribió el técnico** (coma decimal). Convertir con `float(v.replace(",", "."))`.
- Las claves de `datos` son las de `campos` en `planilla/build_planilla.py` (ej. `b_marca`, `m_in`, `a1t`, `n_est`, `q_final`, `p_desc`, `obs`). En la planilla Excel cada clave es además un **nombre definido** (Fórmulas → Administrador de nombres), así que el generador puede leer cualquiera de las dos fuentes por nombre.
- En `prueba`, la fila `t = 0` corresponde al nivel estático (`datos.n_est`).
- Fotos con `archivo: null` = sugeridas que no se tomaron.
