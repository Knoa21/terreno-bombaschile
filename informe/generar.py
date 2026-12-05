"""Genera el informe (HTML listo para PDF) desde el paquete que exporta la app de terreno (formato bch-terreno/1).

Uso:  python3 informe/generar.py <carpeta o .zip del paquete> [salida.html]
Luego: node informe/a_pdf.js salida.html salida.pdf
"""
import base64, html, json, math, os, sys, zipfile, datetime

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
EMPRESA = "Bombas Chile SpA – Captación, Depuración y Distribución de Aguas"
DIRECCION = "Camino Público San Pedro 9610, Pudahuel, Santiago, Chile · Fono +56 2 2898 8350 · www.bombaschile.cl"
FIRMA = ("Benjamín Flández J.", "Subgerente de Ingeniería", "Bombas Chile SpA")

OBJETIVOS = {
    "Instalación nueva": "Instalar y poner en marcha el equipo de bombeo en el pozo, verificando su correcto funcionamiento eléctrico e hidráulico mediante una prueba de bombeo.",
    "Reemplazo de bomba": "Reemplazar la bomba del pozo y poner en marcha el equipo, verificando su correcto funcionamiento eléctrico e hidráulico.",
    "Reemplazo de motor": "Reemplazar el motor sumergible y poner en marcha el equipo, verificando su correcto funcionamiento eléctrico e hidráulico.",
    "Reemplazo de bomba y motor": "Reemplazar el conjunto bomba-motor y poner en marcha el equipo, verificando su correcto funcionamiento eléctrico e hidráulico.",
    "Inspección eléctrica": "Inspeccionar el estado eléctrico del equipo de bombeo y su tablero, identificando hallazgos y recomendaciones.",
    "Mantención": "Realizar la mantención del equipo de bombeo y verificar su funcionamiento posterior.",
}


# ---------- utilidades ----------
def esc(x):
    return html.escape("" if x is None else str(x))


def num(s):
    if s is None or s == "":
        return None
    if isinstance(s, (int, float)):
        return float(s)
    try:
        return float(str(s).replace(".", "").replace(",", ".")) if str(s).count(",") == 1 and str(s).count(".") >= 1 else float(str(s).replace(",", "."))
    except ValueError:
        return None


def fmt(v, dec=1):
    if v is None:
        return "—"
    s = f"{v:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def fecha_larga(iso):
    try:
        d = datetime.date.fromisoformat(iso)
        return f"{d.day} de {MESES[d.month - 1]} de {d.year}"
    except Exception:
        return iso or "—"


def fecha_corta(iso):
    try:
        d = datetime.date.fromisoformat(iso)
        return d.strftime("%d-%m-%Y")
    except Exception:
        return iso or "—"


def b64(path, mime):
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


class Paquete:
    def __init__(self, ruta):
        self.zip = zipfile.ZipFile(ruta) if ruta.lower().endswith(".zip") else None
        self.dir = None if self.zip else ruta
        self.j = json.loads(self.leer("datos.json").decode("utf-8"))

    def leer(self, nombre):
        if self.zip:
            return self.zip.read(nombre)
        with open(os.path.join(self.dir, nombre), "rb") as f:
            return f.read()

    def foto(self, nombre):
        try:
            return "data:image/jpeg;base64," + base64.b64encode(self.leer(nombre)).decode()
        except Exception:
            return None


# ---------- gráfico ----------
def grafico(puntos, titulo_x, color="#003F94", ancho=640, alto=230, nivel_ref=None, etiqueta_ref=None):
    """Línea nivel vs tiempo, eje Y invertido (profundidad crece hacia abajo)."""
    pts = [(t, n) for t, n in puntos if n is not None]
    if len(pts) < 2:
        return '<p class="nota">Sin lecturas suficientes para graficar.</p>'
    ml, mr, mt, mb = 48, 16, 12, 34
    W, H = ancho - ml - mr, alto - mt - mb
    tmax = max(t for t, _ in pts) or 1
    ys = [n for _, n in pts] + ([nivel_ref] if nivel_ref is not None else [])
    y0 = math.floor(min(ys)) - (1 if min(ys) > 1 else 0)
    y1 = math.ceil(max(ys)) + 1
    paso = max(1, math.ceil((y1 - y0) / 6))
    X = lambda t: ml + W * t / tmax
    Y = lambda n: mt + H * (n - y0) / (y1 - y0)
    g = [f'<svg viewBox="0 0 {ancho} {alto}" class="graf" role="img">']
    v = y0
    while v <= y1:
        g.append(f'<line x1="{ml}" x2="{ml+W}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="grid"/><text x="{ml-6}" y="{Y(v)+3.5:.1f}" class="eje" text-anchor="end">{fmt(v,0)}</text>')
        v += paso
    pasos_t = [1, 2, 5, 10, 15, 30, 60, 120, 240, 480]
    pt = next((p for p in pasos_t if tmax / p <= 8), 480)
    t = 0
    while t <= tmax:
        g.append(f'<text x="{X(t):.1f}" y="{mt+H+16}" class="eje" text-anchor="middle">{t}</text>')
        t += pt
    g.append(f'<text x="{ml+W/2}" y="{alto-2}" class="eje" text-anchor="middle">{esc(titulo_x)}</text>')
    g.append(f'<text x="12" y="{mt+H/2}" class="eje" text-anchor="middle" transform="rotate(-90 12 {mt+H/2})">Nivel (m bajo boca de pozo)</text>')
    if nivel_ref is not None:
        g.append(f'<line x1="{ml}" x2="{ml+W}" y1="{Y(nivel_ref):.1f}" y2="{Y(nivel_ref):.1f}" class="ref"/><text x="{ml+W-4}" y="{Y(nivel_ref)-4:.1f}" class="eje" text-anchor="end">{esc(etiqueta_ref)}</text>')
    d = " ".join(f"{'M' if i == 0 else 'L'}{X(t):.1f},{Y(n):.1f}" for i, (t, n) in enumerate(pts))
    g.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>')
    for t, n in pts:
        g.append(f'<circle cx="{X(t):.1f}" cy="{Y(n):.1f}" r="2.6" fill="{color}" stroke="#fff" stroke-width="1"/>')
    tl, nl = pts[-1]
    g.append(f'<text x="{X(tl)-6:.1f}" y="{Y(nl)+16:.1f}" class="lbl" text-anchor="end">{fmt(nl,2)} m</text>')
    g.append("</svg>")
    return "".join(g)


# ---------- armado ----------
def generar(ruta):
    P = Paquete(ruta)
    J = P.j
    inf, res = J["informe"], J["resultados"]
    D = inf["datos"]
    d = lambda k: (D.get(k) or "").strip() if isinstance(D.get(k), str) else D.get(k)
    n = lambda k: num(D.get(k))

    def val(k, u="", dec=None):
        x = d(k)
        if not x:
            return "—"
        if dec is not None and num(x) is not None:
            x = fmt(num(x), dec)
        return f"{esc(x)} {u}".strip()

    tipo = d("tipo") or "INFORME DE PUESTA EN MARCHA"
    es_insp = "INSPECC" in tipo.upper()
    cliente, pozo = d("cliente") or "—", d("pozo") or "—"
    ubic = ", ".join(x for x in [d("sector"), d("comuna"), d("region")] if x) or "—"
    utm = f"E {fmt(n('utm_e'),0)} · N {fmt(n('utm_n'),0)} · Huso {esc(d('huso'))} (WGS 84)" if n("utm_e") and n("utm_n") else "—"
    estado = res.get("estado", "")
    ecls = "bad" if estado.startswith("NO") else "na" if estado.startswith("INCOMPLETO") else "warn" if "OBSERV" in estado else "ok"
    logo = b64(os.path.join(RAIZ, "proyecto", "logo_bch_azul_1200px.png"), "image/png")
    # logo del encabezado: 32 px CSS de alto (≈ 8,5 mm, ≈ 32 mm de ancho), a 3x para impresión nítida
    import io
    from PIL import Image
    _im = Image.open(os.path.join(RAIZ, "proyecto", "logo_bch_azul.png"))
    _buf = io.BytesIO(); _im.resize((round(96 * _im.width / _im.height), 96), Image.LANCZOS).save(_buf, "PNG")
    simbolo = "data:image/png;base64," + base64.b64encode(_buf.getvalue()).decode()

    # cálculos de apoyo
    V = [n(k) for k in ("v12", "v23", "v31")]
    I = [n(k) for k in ("i1", "i2", "i3")]
    vavg = sum(V) / 3 if all(x is not None for x in V) else None
    iavg = sum(I) / 3 if all(x is not None for x in I) else None
    dv = max(abs(x - vavg) for x in V) / vavg if vavg else None
    di = max(abs(x - iavg) for x in I) / iavg if iavg else None
    prueba = [(r["t"], num(r.get("n"))) for r in inf.get("prueba", [])]
    if prueba and prueba[0][1] is None and n("n_est") is not None:
        prueba[0] = (0, n("n_est"))
    recup = [(r["t"], num(r.get("n"))) for r in inf.get("recup", [])]
    nd, abat, qf, qesp = res.get("nivel_dinamico_final"), res.get("abatimiento"), res.get("caudal_final"), res.get("caudal_especifico")
    pb = n("prof_bomba") if n("prof_bomba") is not None else n("col_largo")
    sumer = pb - nd if (pb is not None and nd is not None) else None
    chequeos = res.get("chequeos", [])

    def pill(e):
        c = {"Cumple": "ok", "Observación": "warn", "No cumple": "bad"}.get(e, "na")
        ic = {"ok": "✓", "warn": "!", "bad": "✕"}.get(c, "–")
        return f'<span class="pill {c}"><b>{ic}</b> {esc(e)}</span>'

    def kv(filas):
        return '<table class="kv">' + "".join(f"<tr><th>{esc(a)}</th><td>{b}</td></tr>" for a, b in filas) + "</table>"

    h = []
    # ===== PORTADA =====
    h.append(f'''<section class="portada">
  <img class="p-logo" src="{logo}" alt="Bombas Chile">
  <div class="p-centro">
    <div class="p-tipo">{esc(tipo)}</div>
    <h1>{esc(cliente)}</h1>
    <div class="p-pozo">{esc(pozo)}</div>
    <table class="p-datos">
      <tr><th>Ubicación</th><td>{esc(ubic)}</td></tr>
      <tr><th>Coordenadas UTM</th><td>{utm}</td></tr>
      <tr><th>Fecha del trabajo</th><td>{fecha_larga(d("fecha"))}</td></tr>
      <tr><th>N° de informe</th><td>{esc(d("n_informe") or "—")}</td></tr>
    </table>
    <div class="estado {ecls}">Resultado: {esc(estado)}</div>
  </div>
  <div class="p-pie"><b>Bombas Chile SpA</b> · Captación, Depuración y Distribución de Aguas<br>{esc(DIRECCION)}</div>
</section>''')

    # ===== 1. RESUMEN =====
    tiles = [("Caudal final", fmt(qf, 1), "L/s"), ("Nivel dinámico", fmt(nd, 2), "m"), ("Abatimiento", fmt(abat, 2), "m"),
             ("Caudal específico", fmt(qesp, 2), "L/s/m"), ("Sumergencia", fmt(sumer, 1), "m"), ("Corriente promedio", fmt(iavg, 1), "A")]
    filas = "".join(f'<tr><td>{esc(c["indicador"])}</td><td class="num">{esc(c["texto"])}</td><td class="crit">{esc(c["criterio"])}</td><td>{pill(c["estado"])}</td></tr>'
                    + (f'<tr class="com"><td colspan="4">{esc(c["comentario"])}</td></tr>' if c.get("comentario") else "") for c in chequeos)
    falt = res.get("faltantes") or []
    h.append(f'''<section class="pag">
<h2><span>1</span>Resumen de resultados</h2>
<div class="estado {ecls} grande">{esc(estado)}</div>
<div class="tiles">{"".join(f'<div class="tile"><small>{a}</small><b>{b}</b><i>{u}</i></div>' for a, b, u in tiles)}</div>
<table class="tabla chk"><thead><tr><th>Indicador</th><th class="num">Valor</th><th>Criterio</th><th>Estado</th></tr></thead><tbody>{filas}</tbody></table>
{('<p class="nota"><b>Datos faltantes:</b> ' + esc(", ".join(falt)) + "</p>") if falt else ""}
<p class="nota">Criterios: NEMA MG-1 (desbalance de voltaje), recomendaciones Franklin Electric / KSB (desbalance de corriente, aislación AIM, sumergencia) y criterios internos de Bombas Chile.</p>
''')

    # ===== 2. OBJETIVO =====
    obj = OBJETIVOS.get(d("objetivo"), "Verificar el funcionamiento del equipo de bombeo.")
    h.append(f'<h2><span>2</span>Objetivo del trabajo</h2><p>{esc(obj)}</p>')
    equipo = [("Técnico responsable", val("tecnico1")), ("Técnico de apoyo", val("tecnico2")), ("Recibe por el cliente", val("recibe")),
              ("Fecha y hora de inicio", f'{fecha_corta(d("fecha"))} {esc(d("hora") or "")}'.strip())]
    h.append(kv(equipo))

    # ===== 3. ANTECEDENTES =====
    bomba = [("Marca y modelo", f'{val("b_marca")} {esc(d("b_modelo") or "")}'), ("N° de serie", val("b_serie")), ("N° de etapas", val("b_etapas")),
             ("Punto de diseño", f'{val("b_q","L/s")} @ {val("b_h","m.c.a.")}'), ("Columna", f'{val("col_diam","pulg")} · {val("col_mat")} · {val("col_largo","m")}'),
             ("Profundidad de la bomba", val("prof_bomba", "m")), ("Válvula de retención", val("retencion"))]
    motor = [("Marca y modelo", f'{val("m_marca")} {esc(d("m_modelo") or "")}'), ("N° de serie", val("m_serie")), ("Potencia", f'{val("m_hp","HP")} / {val("m_kw","kW")}'),
             ("Tensión / corriente nominal", f'{val("m_v","V")} / {val("m_in","A")}'), ("Velocidad", val("m_rpm", "rpm")), ("Arranque", val("arranque"))]
    cables = [("Líneas de cable", val("cab_lineas")), ("Largo por línea", val("cab_largo", "m")), ("Sección", val("cab_seccion")), ("Tipo de mufa", val("mufa"))]
    tablero = [("Interruptor automático", val("int_aut", "A")), ("Relé térmico", val("rele_t", "A")), ("Relé de asimetría", val("rele_asim", "%")),
               ("Temporizador Y-Δ", val("temporizador", "s")), ("Protección por nivel", val("prot_nivel")), ("Variador", val("vdf")),
               ("Puesta a tierra", val("r_tierra", "Ω"))]
    h.append(f'''<h2><span>3</span>Antecedentes del equipo</h2>
<div class="dos"><div><h3>Bomba y columna</h3>{kv(bomba)}</div><div><h3>Motor</h3>{kv(motor)}</div></div>
<div class="dos"><div><h3>Cables</h3>{kv(cables)}</div><div><h3>Tablero y protecciones</h3>{kv(tablero)}</div></div>''')

    # ===== 4. BITÁCORA =====
    bit = inf.get("bitacora") or []
    h.append('<h2><span>4</span>Bitácora de trabajos</h2>')
    h.append('<table class="tabla"><thead><tr><th style="width:22%">Fecha</th><th>Actividad</th></tr></thead><tbody>'
             + ("".join(f'<tr><td>{fecha_corta(b.get("f"))}</td><td>{esc(b.get("a"))}</td></tr>' for b in bit) or '<tr><td colspan="2">—</td></tr>') + "</tbody></table>")

    # ===== 5. MEDICIONES ELÉCTRICAS =====
    def cel(v, dec=1):
        return f'<td class="num">{fmt(v, dec)}</td>'
    mmax, mv = n("megger_max"), d("megger_v")
    def ais(k):
        v = n(k)
        if v is None:
            return '<td class="num">—</td>'
        return f'<td class="num">{"&gt; " + fmt(mmax,0) if (mmax and v >= mmax) else fmt(v, 2 if v < 10 else 0)}</td>'
    h.append(f'''<h2><span>5</span>Mediciones eléctricas</h2>
<p class="nota">Mediciones en operación, con el equipo a régimen.</p>
<table class="tabla"><thead><tr><th></th><th class="num">L1-L2 / L1</th><th class="num">L2-L3 / L2</th><th class="num">L3-L1 / L3</th><th class="num">Promedio</th><th class="num">Desbalance</th></tr></thead><tbody>
<tr><td>Voltaje entre fases (V)</td>{cel(V[0])}{cel(V[1])}{cel(V[2])}{cel(vavg)}<td class="num">{fmt(dv*100 if dv is not None else None)} %</td></tr>
<tr><td>Voltaje fase-neutro (V)</td>{cel(n("v1n"))}{cel(n("v2n"))}{cel(n("v3n"))}<td class="num">—</td><td class="num">—</td></tr>
<tr><td>Corriente (A)</td>{cel(I[0])}{cel(I[1])}{cel(I[2])}{cel(iavg)}<td class="num">{fmt(di*100 if di is not None else None)} %</td></tr>
</tbody></table>
<div class="dos"><div>{kv([("Potencia activa medida", val("kw_med","kW")), ("Factor de potencia", val("fp")), ("Sentido de giro verificado", val("giro")), ("Frecuencia", val("hz","Hz")), ("Horómetro", val("horometro","h"))])}</div>
<div><h3>Aislación motor + cable (MΩ){" · prueba a " + esc(mv) + " V" if mv else ""}</h3>
<table class="tabla"><thead><tr><th class="num">L1-L2</th><th class="num">L2-L3</th><th class="num">L3-L1</th><th class="num">L1-T</th><th class="num">L2-T</th><th class="num">L3-T</th></tr></thead>
<tbody><tr>{ais("a12")}{ais("a23")}{ais("a31")}{ais("a1t")}{ais("a2t")}{ais("a3t")}</tr></tbody></table>
<p class="nota">"&gt;" indica lectura sobre la escala del instrumento.</p></div></div>''')

    # ===== 6. PRUEBA DE BOMBEO =====
    lect = [(t, nv, num(r.get("q")), num(r.get("p"))) for (t, nv), r in zip(prueba, inf.get("prueba", [])) if nv is not None]
    pozo_kv = [("Profundidad del pozo", val("prof_pozo", "m")), ("Diámetro del pozo", val("diam_pozo", "pulg")), ("Constructor", val("constructor")),
               ("Nivel estático", val("n_est", "m", 2)), ("Medición de caudal", f'{val("aforo")} · {val("aforo_diam","pulg")}'), ("Aspecto del agua", val("agua"))]
    res_kv = [("Nivel dinámico final", f"{fmt(nd,2)} m"), ("Abatimiento", f"{fmt(abat,2)} m"), ("Caudal final", f"{fmt(qf,1)} L/s"),
              ("Caudal específico", f"{fmt(qesp,2)} L/s/m"), ("Presión de descarga", val("p_desc", "bar")), ("Sumergencia", f"{fmt(sumer,1)} m")]
    filas_l = "".join(f'<tr><td class="num">{t}</td><td class="num">{fmt(nv,2)}</td><td class="num">{fmt(q,1)}</td><td class="num">{fmt(p,1)}</td></tr>' for t, nv, q, p in lect)
    rec = [(t, nv) for t, nv in recup if nv is not None]
    filas_r = "".join(f'<tr><td class="num">{t}</td><td class="num">{fmt(nv,2)}</td></tr>' for t, nv in rec)
    h.append(f'''<h2><span>6</span>Prueba de bombeo</h2>
<div class="dos"><div><h3>Pozo</h3>{kv(pozo_kv)}</div><div><h3>Resultados</h3>{kv(res_kv)}</div></div>
<figure><figcaption>Gráfico 1. Descenso del nivel durante la prueba de bombeo</figcaption>{grafico(prueba, "Tiempo de bombeo (min)", nivel_ref=n("n_est"), etiqueta_ref="Nivel estático")}</figure>
{f'<figure><figcaption>Gráfico 2. Recuperación del nivel después de detener la bomba</figcaption>{grafico(rec, "Tiempo desde la detención (min)", color="#0C1A48", nivel_ref=n("n_est"), etiqueta_ref="Nivel estático")}</figure>' if len(rec) > 1 else ""}
<div class="dos"><div><h3>Lecturas de descenso</h3><table class="tabla compacta"><thead><tr><th class="num">t (min)</th><th class="num">Nivel (m)</th><th class="num">Q (L/s)</th><th class="num">P (bar)</th></tr></thead><tbody>{filas_l}</tbody></table></div>
<div>{f'<h3>Lecturas de recuperación</h3><table class="tabla compacta"><thead><tr><th class="num">t (min)</th><th class="num">Nivel (m)</th></tr></thead><tbody>{filas_r}</tbody></table>' if rec else ""}</div></div>''')

    # ===== HALLAZGOS (inspección) =====
    sec = 7
    hall = [x for x in (inf.get("hallazgos") or []) if x.get("h")]
    if es_insp or hall:
        h.append(f'<h2><span>{sec}</span>Hallazgos</h2><table class="tabla"><thead><tr><th>Hallazgo</th><th style="width:14%">Prioridad</th><th>Acción recomendada</th></tr></thead><tbody>'
                 + ("".join(f'<tr><td>{esc(x.get("h"))}</td><td>{esc(x.get("p"))}</td><td>{esc(x.get("a"))}</td></tr>' for x in hall) or '<tr><td colspan="3">Sin hallazgos.</td></tr>') + "</tbody></table>")
        sec += 1

    # ===== OBSERVACIONES Y RECOMENDACIONES =====
    recs = [c for c in chequeos if c["estado"] in ("Observación", "No cumple") and c.get("comentario")]
    h.append(f'<h2><span>{sec}</span>Observaciones y recomendaciones</h2>')
    if d("obs"):
        h.append(f'<h3>Observaciones del técnico</h3><p>{esc(d("obs"))}</p>')
    h.append('<h3>Recomendaciones</h3>' + ('<ul class="recs">' + "".join(f'<li><b>{esc(c["indicador"])} ({esc(c["texto"])}):</b> {esc(c["comentario"])}.</li>' for c in recs) + "</ul>" if recs
                                          else "<p>No se registran recomendaciones: todos los indicadores están dentro de rango.</p>"))
    sec += 1

    # ===== CONCLUSIÓN Y FIRMAS =====
    concl = {
        "ok": "El equipo quedó operando correctamente. Todos los indicadores eléctricos e hidráulicos medidos están dentro de los rangos aceptados.",
        "warn": "El equipo quedó operando. Los indicadores principales están dentro de rango, con las observaciones indicadas en este informe, que se recomienda atender.",
        "bad": "El equipo presenta indicadores fuera de rango que requieren corrección antes de su operación normal, según lo indicado en este informe.",
        "na": "El informe tiene datos pendientes; la conclusión se completará al contar con ellos.",
    }[ecls]
    h.append(f'''<h2><span>{sec}</span>Conclusión</h2><p class="concl">{esc(concl)}</p>
<div class="firmas"><div><div class="linea"></div><b>{FIRMA[0]}</b><br>{FIRMA[1]}<br>{FIRMA[2]}</div>
<div><div class="linea"></div><b>{esc(d("recibe") or "Recepción conforme")}</b><br>{esc(cliente)}<br>Nombre, firma y fecha</div></div>
</section>''')

    # ===== ANEXO FOTOS =====
    fotos = [f for f in J.get("fotos", []) if f.get("archivo")]
    if fotos:
        celdas = []
        for i, f in enumerate(fotos, 1):
            src = P.foto(f["archivo"])
            if src:
                celdas.append(f'<figure class="foto"><img src="{src}" alt=""><figcaption>Figura {i}. {esc(f["descripcion"])}</figcaption></figure>')
        h.append(f'<section class="pag anexo"><h2><span>A</span>Anexo: registro fotográfico</h2><div class="fotos">{"".join(celdas)}</div></section>')

    titulo = f'{tipo.title()} – {cliente} – {pozo}'
    css = open(os.path.join(AQUI, "informe.css"), encoding="utf-8").read()
    cs = lambda x: '"' + str(x).replace("\\", "").replace('"', "'") + '"'
    css += f"""
@page{{size:A4;margin:22mm 16mm 20mm 18mm;
  @top-left{{content:image-set(url("{simbolo}") 3x);vertical-align:bottom;padding-bottom:3mm}}
  @top-right{{content:{cs(pozo + "  ·  " + cliente)};font:600 8pt Inter,Arial,sans-serif;color:#003F94;vertical-align:bottom;padding-bottom:4mm}}
  @bottom-left{{content:{cs(EMPRESA)} "\\A" {cs(DIRECCION)};white-space:pre;font:7pt Inter,Arial,sans-serif;color:#5A6275;vertical-align:top;padding-top:3mm}}
  @bottom-right{{content:"Página " counter(page) " de " counter(pages);font:7.5pt Inter,Arial,sans-serif;color:#5A6275;vertical-align:top;padding-top:3mm}}}}
@page:first{{margin:0;@top-left{{content:none}}@top-right{{content:none}}@bottom-left{{content:none}}@bottom-right{{content:none}}}}
"""
    return f'''<!doctype html><html lang="es-CL"><head><meta charset="utf-8"><title>{esc(titulo)}</title>
<style>{css}</style></head><body>{"".join(h)}</body></html>'''


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    salida = sys.argv[2] if len(sys.argv) > 2 else "informe.html"
    with open(salida, "w", encoding="utf-8") as f:
        f.write(generar(sys.argv[1]))
    print("Listo:", salida)
