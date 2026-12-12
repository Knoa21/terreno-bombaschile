"""Gráficos y cálculos de análisis del informe (versión 1.1).
Todo en SVG simple, con el mismo estilo sobrio del informe: azul #003F94, azul marino #0C1A48, grises."""
import math

AZUL, MARINO, CLARO, GRIS = "#003F94", "#0C1A48", "#DDE3F0", "#6B6B6B"


def _f(v, dec=1):
    if v is None:
        return "–"
    s = f"{v:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def _paso(rango, objetivo=6):
    for x in [0.5, 1, 2, 5, 10, 20, 25, 50, 100, 200, 500]:
        if rango / x <= objetivo:
            return x
    return 1000


# Hazen-Williams: C según material (tubería en uso) y diámetro interior ≈ diámetro nominal
C_HW = {"Acero galvanizado": 120, "Acero negro": 120, "PVC": 150, "HDPE": 150, "Manguera flexible": 140, "Acero inoxidable": 140}


def pulg(s):
    """'8\"' -> 8.0 ; '2 1/2\"' -> 2.5"""
    t = str(s or "").replace('"', "").replace("″", "").replace(",", ".").strip()
    if not t:
        return None
    try:
        partes = t.split()
        v = float(partes[0])
        if len(partes) > 1 and "/" in partes[1]:
            a, b = partes[1].split("/")
            v += float(a) / float(b)
        return v
    except (ValueError, ZeroDivisionError):
        return None


def perdida_hw(q_ls, d_pulg, largo, material):
    """Pérdida de carga (m): fricción con Hazen-Williams + 10 % por singularidades."""
    if not (q_ls and d_pulg and largo):
        return None
    c = C_HW.get(material, 120)
    # + 10 % por pérdidas singulares (codos, válvulas, uniones)
    return 1.10 * 10.67 * largo * (q_ls / 1000) ** 1.852 / (c ** 1.852 * (d_pulg * 0.0254) ** 4.87)


# ---------------------------------------------------------------- cálculos
def calcular(d, n, res, chequeos):
    """Devuelve un dict con los valores de análisis (None si falta algún dato)."""
    nd, qf = res.get("nivel_dinamico_final"), res.get("caudal_final")
    abat, qesp = res.get("abatimiento"), res.get("caudal_especifico")
    p = n("p_desc")
    lcol = n("col_largo") + (n("col_largo2") or 0) if n("col_largo") is not None else None
    pb = n("prof_bomba") if n("prof_bomba") is not None else lcol
    # altura dinámica total = nivel dinámico + pérdidas en la columna + (presión en la boca del pozo, que ya incluye
    # la impulsión hasta el tranque o estanque) o, sin manómetro, + desnivel hasta la descarga + pérdidas en la impulsión
    hf_col = perdida_hw(qf, pulg(d("col_diam")), n("col_largo") or pb, d("col_mat"))
    if hf_col is not None and n("col_largo2") and pulg(d("col_diam2")):   # columna con un segundo diámetro
        hf_col += perdida_hw(qf, pulg(d("col_diam2")), n("col_largo2"), d("col_mat"))
    hf_imp = perdida_hw(qf, pulg(d("imp_diam")), n("imp_largo"), d("imp_mat"))
    z = n("z_desc")
    if nd is not None and p is not None:
        hdin, modo_h = nd + p * 10.197 + (hf_col or 0), "presion"
    elif nd is not None and z is not None:
        hdin, modo_h = nd + (hf_col or 0) + z + (hf_imp or 0), "desnivel"
    else:
        hdin, modo_h = None, None
    V = [n(k) for k in ("v12", "v23", "v31")]
    I = [n(k) for k in ("i1", "i2", "i3")]
    vavg = sum(V) / 3 if all(x is not None for x in V) else None
    iavg = sum(I) / 3 if all(x is not None for x in I) else None
    fp = n("fp")
    pel_calc = math.sqrt(3) * vavg * iavg * fp / 1000 if (vavg and iavg and fp) else None
    pel = n("kw_med") or pel_calc
    phid = 9.81 * (qf / 1000) * hdin if (qf and hdin) else None
    efic = phid / pel if (phid and pel) else None
    carga = iavg / n("m_in") if (iavg and n("m_in")) else None
    kwh_m3 = pel / (qf * 3.6) if (pel and qf) else None
    horas = n("horas_dia")
    kwh_mes = pel * horas * 30 if (pel and horas) else None
    costo = kwh_mes * n("tarifa") if (kwh_mes and n("tarifa")) else None
    curva = sorted((n(f"curva_q{i}"), n(f"curva_h{i}")) for i in range(1, 6) if n(f"curva_q{i}") is not None and n(f"curva_h{i}") is not None)
    return dict(nd=nd, qf=qf, abat=abat, qesp=qesp, p=p, hdin=hdin, hf_col=hf_col, hf_imp=hf_imp, z=z, modo_h=modo_h, V=V, I=I, vavg=vavg, iavg=iavg, fp=fp, pel=pel,
                pel_medida=bool(n("kw_med")), phid=phid, efic=efic, carga=carga, kwh_m3=kwh_m3, kwh_mes=kwh_mes, costo=costo,
                horas=horas, pb=pb, curva=curva, n_est=n("n_est"), prof_pozo=n("prof_pozo"), sumer_min=n("sumer_min"),
                diam_pozo=d("diam_pozo").replace('"', "").strip(), col_diam=" / ".join(x for x in (d("col_diam").replace('"', "").strip(), d("col_diam2").replace('"', "").strip() if n("col_largo2") else "") if x))


# ---------------------------------------------------------------- gráfico 1: descenso + recuperación
def grafico_niveles(prueba, rec, n_est, pb, ancho=620, alto=250):
    pts = [(t, v) for t, v in prueba if v is not None]
    if len(pts) < 2:
        return ""
    t_fin = pts[-1][0]
    rp = [(t_fin + t, v) for t, v in rec if v is not None]
    todos = pts + rp
    ml, mr, mt, mb = 46, 112, 12, 34
    W, H = ancho - ml - mr, alto - mt - mb
    tmax = max(t for t, _ in todos) or 1
    ys = [v for _, v in todos] + [x for x in (n_est, pb) if x is not None]
    paso = _paso(max(ys) - 0)
    y0, y1 = 0, math.ceil(max(ys) * 1.04 / paso) * paso
    X = lambda t: ml + W * t / tmax
    Y = lambda v: mt + H * (v - y0) / (y1 - y0)
    g = [f'<svg viewBox="0 0 {ancho} {alto}" class="graf">']
    v = y0
    while v <= y1 + 1e-9:
        g.append(f'<line x1="{ml}" x2="{ml+W}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#d0d0d0" stroke-width=".5"/><text x="{ml-5}" y="{Y(v)+3.5:.1f}" text-anchor="end">{_f(v,0 if paso>=1 else 1)}</text>')
        v += paso
    if rp:
        g.append(f'<rect x="{X(t_fin):.1f}" y="{mt}" width="{ml+W-X(t_fin):.1f}" height="{H}" fill="#F3F5FA"/>')
        g.append(f'<line x1="{X(t_fin):.1f}" x2="{X(t_fin):.1f}" y1="{mt}" y2="{mt+H}" stroke="{GRIS}" stroke-width=".7" stroke-dasharray="3 3"/>')
        g.append(f'<text x="{(X(0)+X(t_fin))/2:.1f}" y="{mt+H-6}" text-anchor="middle" fill="{GRIS}">Bombeo</text>')
        g.append(f'<text x="{(X(t_fin)+ml+W)/2:.1f}" y="{mt+H-6}" text-anchor="middle" fill="{GRIS}">Recuperación</text>')
    g.append(f'<rect x="{ml}" y="{mt}" width="{W}" height="{H}" fill="none" stroke="#000" stroke-width=".6"/>')
    pt = _paso(tmax, 8)
    t = 0
    while t <= tmax:
        g.append(f'<text x="{X(t):.1f}" y="{mt+H+14}" text-anchor="middle">{_f(t,0)}</text>')
        t += pt
    g.append(f'<text x="{ml+W/2}" y="{alto-3}" text-anchor="middle">Tiempo desde el inicio de la prueba (min)</text>')
    g.append(f'<text x="11" y="{mt+H/2}" text-anchor="middle" transform="rotate(-90 11 {mt+H/2})">Profundidad (m)</text>')
    for val, nom, dash in ((n_est, "Nivel estático", "4 3"), (pb, "Bomba", "1.5 2.5")):
        if val is not None:
            g.append(f'<line x1="{ml}" x2="{ml+W}" y1="{Y(val):.1f}" y2="{Y(val):.1f}" stroke="{GRIS}" stroke-width=".9" stroke-dasharray="{dash}"/>'
                     f'<text x="{ml+W+5}" y="{Y(val)+3.5:.1f}">{nom} {_f(val,1)} m</text>')
    d1 = " ".join(f"{'M' if i == 0 else 'L'}{X(t):.1f},{Y(v):.1f}" for i, (t, v) in enumerate(pts))
    g.append(f'<path d="{d1}" fill="none" stroke="{AZUL}" stroke-width="1.8"/>')
    g += [f'<circle cx="{X(t):.1f}" cy="{Y(v):.1f}" r="2.2" fill="{AZUL}"/>' for t, v in pts]
    if rp:
        d2 = " ".join(f"{'M' if i == 0 else 'L'}{X(t):.1f},{Y(v):.1f}" for i, (t, v) in enumerate(rp))
        g.append(f'<path d="{d2}" fill="none" stroke="{MARINO}" stroke-width="1.8" stroke-dasharray="5 2"/>')
        g += [f'<rect x="{X(t)-2:.1f}" y="{Y(v)-2:.1f}" width="4" height="4" fill="{MARINO}"/>' for t, v in rp]
    tl, vl = pts[-1]
    g.append(f'<text x="{ml+W+5}" y="{Y(vl)+3.5:.1f}" font-weight="700">Nivel dinámico {_f(vl,2)} m</text>')
    g.append("</svg>")
    return "".join(g)


# ---------------------------------------------------------------- gráfico 2: esquema del pozo
def esquema_pozo(a, ancho=300, alto=446):
    prof = a["prof_pozo"] or max(x for x in (a["pb"], a["nd"], a["n_est"], 10) if x is not None) * 1.2
    ml, mt, mb = 52, 34, 32
    H = alto - mt - mb
    Y = lambda v: mt + H * v / prof
    x0, x1 = ml + 40, ml + 120   # pared del pozo
    cx = (x0 + x1) / 2
    g = [f'<svg viewBox="0 0 {ancho} {alto}" class="graf esquema">']
    # terreno
    g.append(f'<rect x="{ml}" y="{mt-10}" width="{x0-ml}" height="10" fill="#C8B79A"/><rect x="{x1}" y="{mt-10}" width="{ml+160-x1}" height="10" fill="#C8B79A"/>')
    g.append(f'<line x1="{ml}" x2="{ml+160}" y1="{mt}" y2="{mt}" stroke="#000" stroke-width=".8"/>')
    # agua
    if a["nd"] is not None:
        g.append(f'<rect x="{x0}" y="{Y(a["nd"]):.1f}" width="{x1-x0}" height="{Y(prof)-Y(a["nd"]):.1f}" fill="{CLARO}"/>')
    # pared
    g.append(f'<line x1="{x0}" x2="{x0}" y1="{mt}" y2="{Y(prof):.1f}" stroke="#000" stroke-width="1.4"/><line x1="{x1}" x2="{x1}" y1="{mt}" y2="{Y(prof):.1f}" stroke="#000" stroke-width="1.4"/>')
    g.append(f'<line x1="{x0}" x2="{x1}" y1="{Y(prof):.1f}" y2="{Y(prof):.1f}" stroke="#000" stroke-width="1.4"/>')
    # escala
    paso = _paso(prof, 8)
    v = 0
    while v <= prof + 1e-9:
        g.append(f'<line x1="{ml-4}" x2="{ml}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#000" stroke-width=".6"/><text x="{ml-6}" y="{Y(v)+3.5:.1f}" text-anchor="end">{_f(v,0)}</text>')
        v += paso
    g.append(f'<line x1="{ml}" x2="{ml}" y1="{mt}" y2="{Y(prof):.1f}" stroke="#000" stroke-width=".6"/>')
    g.append(f'<text x="12" y="{mt+H/2}" text-anchor="middle" transform="rotate(-90 12 {mt+H/2})">Profundidad (m)</text>')
    # columna y bomba
    if a["pb"] is not None:
        g.append(f'<line x1="{cx}" x2="{cx}" y1="{mt-14}" y2="{Y(a["pb"]):.1f}" stroke="{MARINO}" stroke-width="3"/>')
        g.append(f'<rect x="{cx-9}" y="{Y(a["pb"]):.1f}" width="18" height="16" fill="{AZUL}"/>')
        g.append(f'<rect x="{cx-8}" y="{Y(a["pb"])+16:.1f}" width="16" height="16" fill="{MARINO}"/>')
    # diámetros
    if a.get("col_diam") and a["pb"] is not None:
        g.append(f'<text x="{cx-6}" y="{mt-16}" text-anchor="end">Columna Ø {a["col_diam"].replace(" / ", "″ / ")}″</text>')
    if a.get("diam_pozo"):
        yb = Y(prof) + 12
        g.append(f'<line x1="{x0}" x2="{x1}" y1="{yb:.1f}" y2="{yb:.1f}" stroke="#000" stroke-width=".6" marker-start="url(#fl)" marker-end="url(#fl)"/>'
                 f'<defs><marker id="fl" viewBox="0 0 8 8" refX="4" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L8,4 L0,8 z" fill="#000"/></marker></defs>'
                 f'<text x="{cx}" y="{yb+13:.1f}" text-anchor="middle">Pozo Ø {a["diam_pozo"]}″</text>')
    # niveles (etiquetas a la derecha)
    marcas = []
    if a["n_est"] is not None:
        g.append(f'<line x1="{x0}" x2="{x1}" y1="{Y(a["n_est"]):.1f}" y2="{Y(a["n_est"]):.1f}" stroke="{AZUL}" stroke-width="1" stroke-dasharray="4 3"/>')
        marcas.append((Y(a["n_est"]), f'Nivel estático: {_f(a["n_est"],2)} m'))
    if a["nd"] is not None:
        g.append(f'<line x1="{x0}" x2="{x1}" y1="{Y(a["nd"]):.1f}" y2="{Y(a["nd"]):.1f}" stroke="{AZUL}" stroke-width="1.6"/>')
        marcas.append((Y(a["nd"]), f'Nivel dinámico: {_f(a["nd"],2)} m'))
    if a["pb"] is not None:
        marcas.append((Y(a["pb"]) + 8, f'Bomba: {_f(a["pb"],1)} m'))
    marcas.append((Y(prof) - 2, f'Fondo del pozo: {_f(prof,0)} m' if a["prof_pozo"] else "Fondo (sin dato)"))
    # evitar que se monten
    marcas.sort()
    ult = -99
    for y, txt in marcas:
        yy = max(y, ult + 13)
        g.append(f'<line x1="{x1+2}" x2="{x1+12}" y1="{y:.1f}" y2="{yy:.1f}" stroke="{GRIS}" stroke-width=".5"/><text x="{x1+14}" y="{yy+3.5:.1f}">{txt}</text>')
        ult = yy
    # sumergencia
    if a["pb"] is not None and a["nd"] is not None and a["pb"] > a["nd"]:
        xs = x0 - 10
        g.append(f'<line x1="{xs}" x2="{xs}" y1="{Y(a["nd"]):.1f}" y2="{Y(a["pb"]):.1f}" stroke="{MARINO}" stroke-width=".8"/>'
                 f'<line x1="{xs-3}" x2="{xs+3}" y1="{Y(a["nd"]):.1f}" y2="{Y(a["nd"]):.1f}" stroke="{MARINO}" stroke-width=".8"/>'
                 f'<line x1="{xs-3}" x2="{xs+3}" y1="{Y(a["pb"]):.1f}" y2="{Y(a["pb"]):.1f}" stroke="{MARINO}" stroke-width=".8"/>'
                 f'<text transform="translate({xs-5},{(Y(a["nd"])+Y(a["pb"]))/2:.1f}) rotate(-90)" text-anchor="middle">Sumergencia <tspan font-weight="700">{_f(a["pb"]-a["nd"],1)} m</tspan></text>')
    g.append("</svg>")
    return "".join(g)


# ---------------------------------------------------------------- gráfico 3: curva de la bomba
def grafico_curva(curva, q_op, h_op, q_dis, h_dis, ancho=620, alto=250):
    if len(curva) < 3:
        return "", None
    # ajuste cuadrático H = a + bQ + cQ² (mínimos cuadrados)
    xs, ys = [q for q, _ in curva], [h for _, h in curva]
    S = lambda k: sum(x ** k for x in xs)
    T = lambda k: sum((x ** k) * y for x, y in zip(xs, ys))
    M = [[len(xs), S(1), S(2)], [S(1), S(2), S(3)], [S(2), S(3), S(4)]]
    B = [T(0), T(1), T(2)]
    try:
        det = lambda m: (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1]) - m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0]) + m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))
        D0 = det(M)
        coef = []
        for i in range(3):
            Mi = [row[:] for row in M]
            for r in range(3):
                Mi[r][i] = B[r]
            coef.append(det(Mi) / D0)
    except ZeroDivisionError:
        return "", None
    fh = lambda q: coef[0] + coef[1] * q + coef[2] * q * q
    qmax = max(xs + [x for x in (q_op, q_dis) if x]) * 1.1
    hmax = max(ys + [x for x in (h_op, h_dis) if x]) * 1.15
    ml, mr, mt, mb = 46, 16, 12, 34
    W, H = ancho - ml - mr, alto - mt - mb
    X = lambda q: ml + W * q / qmax
    Y = lambda h: mt + H * (1 - h / hmax)
    g = [f'<svg viewBox="0 0 {ancho} {alto}" class="graf">']
    ph, pq = _paso(hmax), _paso(qmax, 8)
    v = 0
    while v <= hmax:
        g.append(f'<line x1="{ml}" x2="{ml+W}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#d0d0d0" stroke-width=".5"/><text x="{ml-5}" y="{Y(v)+3.5:.1f}" text-anchor="end">{_f(v,0)}</text>')
        v += ph
    v = 0
    while v <= qmax:
        g.append(f'<text x="{X(v):.1f}" y="{mt+H+14}" text-anchor="middle">{_f(v,0)}</text>')
        v += pq
    g.append(f'<rect x="{ml}" y="{mt}" width="{W}" height="{H}" fill="none" stroke="#000" stroke-width=".6"/>')
    g.append(f'<text x="{ml+W/2}" y="{alto-3}" text-anchor="middle">Caudal (L/s)</text>')
    g.append(f'<text x="11" y="{mt+H/2}" text-anchor="middle" transform="rotate(-90 11 {mt+H/2})">Altura (m.c.a.)</text>')
    q_hi = max(xs)
    q_lo = min(xs)
    pts = [(q_lo + (q_hi - q_lo) * i / 60) for i in range(61)]
    d = " ".join(f"{'M' if i == 0 else 'L'}{X(q):.1f},{Y(fh(q)):.1f}" for i, q in enumerate(pts) if fh(q) >= 0)
    g.append(f'<path d="{d}" fill="none" stroke="{AZUL}" stroke-width="1.8"/>')
    g += [f'<circle cx="{X(q):.1f}" cy="{Y(hh):.1f}" r="2" fill="{AZUL}"/>' for q, hh in curva]
    g.append(f'<text x="{X(q_lo)+4:.1f}" y="{Y(fh(q_lo))-6:.1f}" fill="{AZUL}">Curva del fabricante</text>')
    if q_dis and h_dis:
        g.append(f'<circle cx="{X(q_dis):.1f}" cy="{Y(h_dis):.1f}" r="5" fill="#fff" stroke="{MARINO}" stroke-width="1.4"/>'
                 f'<text x="{X(q_dis)-9:.1f}" y="{Y(h_dis)+(-9 if not (q_op and h_op) or h_dis > h_op else 17):.1f}" text-anchor="end" paint-order="stroke" stroke="#fff" stroke-width="3">Diseño: {_f(q_dis,1)} L/s · {_f(h_dis,1)} m</text>')
    if q_op and h_op:
        g.append(f'<path d="M{X(q_op):.1f},{Y(h_op)-6:.1f} L{X(q_op)+6:.1f},{Y(h_op):.1f} L{X(q_op):.1f},{Y(h_op)+6:.1f} L{X(q_op)-6:.1f},{Y(h_op):.1f} Z" fill="{MARINO}"/>'
                 f'<text x="{X(q_op)-9:.1f}" y="{Y(h_op)+(-9 if not (q_dis and h_dis) or h_op >= h_dis else 17) - (5 if q_dis and h_dis and h_op >= h_dis else 0):.1f}" text-anchor="end" font-weight="700" paint-order="stroke" stroke="#fff" stroke-width="3">Operación medida: {_f(q_op,1)} L/s · {_f(h_op,1)} m</text>')
    g.append("</svg>")
    return "".join(g), fh


# ---------------------------------------------------------------- gráfico 4: mediciones por fase
def barras_fase(titulo, etiquetas, valores, nominal, unidad, ancho=300, alto=200):
    if any(v is None for v in valores):
        return ""
    ml, mr, mt, mb = 40, 10, 22, 26
    W, H = ancho - ml - mr, alto - mt - mb
    tope = max(valores + ([nominal] if nominal else [])) * 1.15
    paso = _paso(tope, 5)
    tope = math.ceil(tope / paso) * paso
    Y = lambda v: mt + H * (1 - v / tope)
    g = [f'<svg viewBox="0 0 {ancho} {alto}" class="graf">', f'<text x="{ml}" y="12" font-weight="700">{titulo}</text>']
    v = 0
    while v <= tope:
        g.append(f'<line x1="{ml}" x2="{ml+W}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#e0e0e0" stroke-width=".5"/><text x="{ml-5}" y="{Y(v)+3.5:.1f}" text-anchor="end">{_f(v,0)}</text>')
        v += paso
    bw = W / len(valores) * 0.5
    for i, (e, v) in enumerate(zip(etiquetas, valores)):
        cx = ml + W * (i + 0.5) / len(valores)
        g.append(f'<rect x="{cx-bw/2:.1f}" y="{Y(v):.1f}" width="{bw:.1f}" height="{Y(0)-Y(v):.1f}" fill="{AZUL}"/>'
                 f'<text x="{cx:.1f}" y="{Y(v)-4:.1f}" text-anchor="middle" font-weight="700">{_f(v,1)}</text>'
                 f'<text x="{cx:.1f}" y="{mt+H+14}" text-anchor="middle">{e}</text>')
    if nominal:
        g.append(f'<line x1="{ml}" x2="{ml+W}" y1="{Y(nominal):.1f}" y2="{Y(nominal):.1f}" stroke="{MARINO}" stroke-width="1" stroke-dasharray="5 3"/>'
                 f'<line x1="{ml+W-18}" x2="{ml+W}" y1="8" y2="8" stroke="{MARINO}" stroke-width="1" stroke-dasharray="5 3"/><text x="{ml+W-22}" y="12" text-anchor="end">Nominal {_f(nominal,1)} {unidad}</text>')
    g.append(f'<line x1="{ml}" x2="{ml+W}" y1="{Y(0):.1f}" y2="{Y(0):.1f}" stroke="#000" stroke-width=".6"/>')
    g.append("</svg>")
    return "".join(g)


# ---------------------------------------------------------------- textos
def nota_eficiencia(e):
    if e is None:
        return ""
    if e >= 0.60:
        return "eficiencia adecuada para un conjunto motobomba sumergible"
    if e >= 0.45:
        return "eficiencia aceptable; conviene seguir su evolución en próximas mediciones"
    return "eficiencia baja; se recomienda revisar desgaste de la bomba, selección del equipo o pérdidas en la descarga"


def mantencion(chequeos, a, d):
    estados = [c["estado"] for c in chequeos]
    if "No cumple" in estados:
        plazo = "Antes de dejar el equipo en operación normal se deben corregir los parámetros fuera de rango indicados en este informe; luego, realizar una revisión de control a los 30 días"
    elif "Observación" in estados:
        plazo = "Se recomienda una revisión de control en 3 meses, para verificar la evolución de las observaciones indicadas"
    else:
        plazo = "Se recomienda una revisión preventiva en 6 meses"
    medir = ["voltajes y corrientes por fase", "aislación del motor y cable"]
    if a.get("n_est") is not None:
        medir.append("nivel estático y dinámico")
    medir.append("caudal entregado")
    if d("horometro"):
        medir.append("horas de operación (horómetro)")
    return f"{plazo}. En esa visita se debe medir {', '.join(medir[:-1])} y {medir[-1]}, y compararlos con los valores de este informe."
