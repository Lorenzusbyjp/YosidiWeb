#!/usr/bin/env python3
"""Plano del hero: el ejemplo 2 de la app, dibujado en SVG como lo pinta YOSIDI.

Lee:
  _src/data/planta-ejemplo2.json              geometría (sale de media/herramientas/encabezado
                                               del repo de la app: extrae_planta.py)
  _src/data/planta-ejemplo2-anotaciones.json  dónde coloca el encabezado de la App Store los
                                               rótulos y las cotas (volcado de encabezado.swift)

Estilo, el del encabezado de la ficha (media/guion/GUION-encabezado.md): muros en dos caras
negras, huecos marrones con el arco a puntos, ventanas verde oliva con el vidrio azul claro,
proyección gris a trazos, rótulos en rojo (Arial) y cotas en cadena, grises, con la cifra con
punto en cualquier idioma. Coordenadas en metros, con la y hacia abajo.

La animación es solo CSS (más un contador en js/main.js): la primera estancia se levanta con
una medida del láser, y el resto de la vivienda llega desde ella. Con `prefers-reduced-motion`
el plano sale ya terminado.

Uso desde build.py:  plan_svg.render(lang) -> str (SVG en línea)
Prueba suelta:       python3 _src/scripts/plan_svg.py es > /tmp/plano.svg
"""

import json
import math
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"

# Grosor de línea en metros y el punto de la app que sale de él (la app pinta con 0,75 pt).
LW = 0.04
APP_POINT = LW / 0.75
PATTERNS = {"continuous": [], "dashed": [12, 6], "dotted": [0.8, 3], "dashedDot": [12, 6, 2, 6]}

# Tiempos de la animación, en segundos desde que carga la página.
T_TRACE = 0.6          # el primer trazo, a ojo
TRACE_LEN = 1.3        # de 0 a 80 %: avanza hasta ROUGH; 92 %: llega el láser; 100 %: medida real
ROUGH = 4.57           # lo que mide el trazo a ojo (el mismo que en el encabezado)
T_ROUGH = T_TRACE + 0.80 * TRACE_LEN
T_LASER = T_TRACE + 0.92 * TRACE_LEN
T_ROOM = 2.1           # el resto de la primera estancia
T_HOUSE = 2.75         # el resto de la vivienda, desde la primera estancia hacia fuera
HOUSE_SPAN = 1.3
T_OPENINGS = 3.5
T_LABELS = 3.9
T_DIMS = 4.5
BANDS = 8              # escalones de llegada (una regla CSS por escalón, no un estilo por línea)


def _n(v: float) -> str:
    """Número compacto para el SVG."""
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _dash(pattern):
    if not pattern:
        return None
    k = APP_POINT / 2 if pattern[0] >= 2 else APP_POINT
    return " ".join(_n(p * k) for p in pattern)


def _rgb(c):
    return "#%02x%02x%02x" % tuple(c)


def _seg(a, b):
    ax, ay = a
    bx, by = b
    if abs(ay - by) < 1e-9:
        return f"M{_n(ax)} {_n(ay)}H{_n(bx)}"
    if abs(ax - bx) < 1e-9:
        return f"M{_n(ax)} {_n(ay)}V{_n(by)}"
    return f"M{_n(ax)} {_n(ay)}L{_n(bx)} {_n(by)}"


def _banner(x: float, y: float, width: float, value: str) -> str:
    """El banner de la herramienta Línea de la app (el de encabezado.swift, 822 × 124 de base):
    trazo verde, tipo de línea, la medida en el campo azul, el medidor láser y la confirmación."""
    k = width / 822
    return (
        f'<g class="line-banner" aria-hidden="true" transform="translate({_n(x)} {_n(y)}) scale({k:.6f})">'
        '<rect width="822" height="124" rx="30" fill="#fff" stroke="rgba(0,0,0,.08)" stroke-width="2" filter="url(#banner-shadow)"/>'
        '<path d="M34 86L78 36" stroke="#34C759" stroke-width="7" stroke-linecap="round"/>'
        '<circle cx="86" cy="86" r="6" fill="#34C759"/>'
        '<rect x="118" y="22" width="150" height="80" rx="18" fill="#F2F2F7"/>'
        '<path d="M142 62H216" stroke="#3A3A3C" stroke-width="4"/>'
        '<path d="M232 56l10 11 10-11" stroke="#8E8E93" stroke-width="4" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
        '<rect class="banner-field" x="288" y="22" width="300" height="80" rx="18"/>'
        f'<text class="banner-value" x="438" y="81">{value}</text>'
        '<circle cx="648" cy="62" r="38" fill="#636366"/><circle cx="648" cy="62" r="6" fill="#fff"/>'
        '<path class="banner-laser" d="M656.5 51.8A13 13 0 0 1 656.5 72.2M639.5 72.2A13 13 0 0 1 639.5 51.8'
        'M661.7 46A21 21 0 0 1 661.7 78M634.3 78A21 21 0 0 1 634.3 46" stroke="#fff" stroke-width="4" fill="none"/>'
        '<rect x="708" y="22" width="80" height="80" rx="18" fill="#9FE3AE"/>'
        '<path d="M730 62l13 13 24-26" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        "</g>"
    )


def render(lang: str, title: str = "Floor plan drawn in YOSIDI CAD") -> str:
    plan = json.loads((DATA / "planta-ejemplo2.json").read_text())
    notes = json.loads((DATA / "planta-ejemplo2-anotaciones.json").read_text())
    dec = "." if lang == "en" else ","

    W, H = plan["ancho"], plan["alto"]
    pad = 0.35
    room0 = plan["estancias"][0]
    origin = (room0["x"] + room0["w"] / 2, room0["y"] + room0["h"] / 2)

    def far(p):
        return math.hypot(p[0] - origin[0], p[1] - origin[1])

    reach = max(max(far(l["a"]), far(l["b"])) for l in plan["lineas"])

    def band(p):
        return min(BANDS - 1, int(far(p) / reach * BANDS))

    out = []
    out.append(
        f'<svg class="plan" viewBox="{_n(-pad)} {_n(-pad)} {_n(W + 2 * pad)} {_n(H + 2 * pad)}" '
        f'xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="plan-title" '
        f'data-t-trace="{_n(T_TRACE)}" data-t-rough="{_n(T_ROUGH)}" data-t-laser="{_n(T_LASER)}" '
        f'data-rough="{_n(ROUGH)}" data-full="{_n(room0["w"])}">'
    )
    out.append(f'<title id="plan-title">{title}</title>')
    out.append(
        '<defs><filter id="banner-shadow" x="-10%" y="-30%" width="120%" height="180%">'
        '<feDropShadow dx="0" dy="8" stdDeviation="14" flood-color="#000" flood-opacity=".18"/></filter></defs>'
    )

    # Herramienta de superficie sobre la primera estancia: se tiñe y se va
    out.append(
        f'<rect class="area-tool" x="{_n(room0["x"])}" y="{_n(room0["y"])}" '
        f'width="{_n(room0["w"])}" height="{_n(room0["h"])}"/>'
    )

    # Líneas, agrupadas por aspecto
    groups = {}
    for l in plan["lineas"]:
        is_wall = l["capa"] == "1_Wall" and l["hueco"] is None
        if is_wall and l["zona"] == 0:
            cls = "w0"
        elif is_wall and l["tipo"] == "continuous":
            near = l["a"] if far(l["a"]) <= far(l["b"]) else l["b"]
            cls = f"w b{band(near)}"
            # el trazo sale del extremo más cercano
            if near is l["b"]:
                l = dict(l, a=l["b"], b=l["a"])
        else:
            mid = ((l["a"][0] + l["b"][0]) / 2, (l["a"][1] + l["b"][1]) / 2)
            cls = f"o b{band(mid)}"
        key = (_rgb(l["rgb"]), l["tipo"], cls)
        groups.setdefault(key, []).append(_seg(l["a"], l["b"]))

    for (color, tipo, cls), segs in sorted(groups.items(), key=lambda kv: kv[0][2]):
        dash = _dash(PATTERNS[tipo])
        attrs = f'stroke="{color}"'
        if dash:
            attrs += f' stroke-dasharray="{dash}"'
        if cls.startswith("w"):
            # cada línea es su propio trazo para que se dibuje sola
            out.append(f'<g class="{cls}" {attrs}>' + "".join(f'<path d="{d}" pathLength="1"/>' for d in segs) + "</g>")
        else:
            out.append(f'<g class="{cls}" {attrs}><path d="{"".join(segs)}"/></g>')

    # Arcos de las puertas
    arcs_by_band = {}
    for a in plan["arcos"]:
        cx, cy = a["c"]
        r = a["r"]
        t0, t1 = a["desde"], a["desde"] + a["giro"]
        p0 = (cx + r * math.cos(t0), cy + r * math.sin(t0))
        p1 = (cx + r * math.cos(t1), cy + r * math.sin(t1))
        large = 1 if abs(a["giro"]) > math.pi else 0
        sweep = 1 if a["giro"] > 0 else 0
        d = f"M{_n(p0[0])} {_n(p0[1])}A{_n(r)} {_n(r)} 0 {large} {sweep} {_n(p1[0])} {_n(p1[1])}"
        arcs_by_band.setdefault((band((cx, cy)), _rgb(a["rgb"]), a["tipo"]), []).append(d)
    for (b, color, tipo), ds in sorted(arcs_by_band.items()):
        out.append(
            f'<g class="o b{b}" stroke="{color}" stroke-dasharray="{_dash(PATTERNS[tipo])}">'
            f'<path d="{"".join(ds)}"/></g>'
        )

    # El primer trazo: la cara interior de abajo de la primera estancia, a ojo y luego medida
    c0 = (room0["x"], room0["y"] + room0["h"])
    c1 = (room0["x"] + room0["w"], c0[1])
    out.append(f'<path class="trace" d="{_seg(c0, c1)}" pathLength="1"/>')
    out.append(f'<path class="trace-glow" d="{_seg(c0, c1)}"/>')
    out.append(
        f'<g class="touch" style="--rough:{_n(ROUGH)}px">'
        f'<circle cx="{_n(c0[0])}" cy="{_n(c0[1])}" r="0.5" class="touch-halo"/>'
        f'<circle cx="{_n(c0[0])}" cy="{_n(c0[1])}" r="0.19" class="touch-core"/></g>'
    )

    # Rótulos: nombre y superficie, donde los deja el encabezado
    rot = plan["rotulos"]
    em = notes["labelEm"] * 0.86
    for i, lab in enumerate(sorted(notes["labels"], key=lambda l: far((l["x"], l["y"])))):
        src = min((r for r in rot if r["nombre"] == lab["name"]), key=lambda r: math.hypot(r["x"] - lab["x"], r["y"] - lab["y"]))
        area = f'{src["superficie"]:.2f}'.replace(".", dec) + " m²"
        cls = "lbl lbl-first" if lab["first"] else f"lbl l{i}"
        x, y = lab["x"], lab["y"]
        out.append(
            f'<text class="{cls}" x="{_n(x)}" y="{_n(y - 0.27 * em)}" font-size="{_n(em)}">{lab["name"]}'
            f'<tspan x="{_n(x)}" y="{_n(y + 0.98 * em)}">{area}</tspan></text>'
        )

    # Cotas en cadena: la línea partida por la cifra, marcas a 45° y la cifra con punto
    h = notes["dimText"]
    tk = 0.3 * h * math.sqrt(0.5)
    chain_starts = sorted({d["start"] for d in notes["dimensions"]})
    for d in notes["dimensions"]:
        chain = chain_starts.index(d["start"])
        a = (d["ax"], d["ay"])
        b = (d["bx"], d["by"])
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        vertical = abs(u[1]) > abs(u[0])
        gap = d["nw"] + 0.8 * h if d["fits"] else 0

        def at(s):
            return (a[0] + u[0] * s, a[1] + u[1] * s)

        parts = []
        if gap:
            parts.append(_seg(a, at((L - gap) / 2)))
            parts.append(_seg(at((L + gap) / 2), b))
        else:
            parts.append(_seg(a, b))
        t = (-tk, tk) if vertical else (tk, tk)
        for e in (a, b):
            parts.append(_seg((e[0] - t[0], e[1] - t[1]), (e[0] + t[0], e[1] + t[1])))
        nx, ny = d["nx"], d["ny"]
        rot_attr = f' transform="rotate(-90 {_n(nx)} {_n(ny)})"' if vertical else ""
        out.append(
            f'<g class="dim c{chain}"><path d="{"".join(parts)}"/>'
            f'<text x="{_n(nx)}" y="{_n(ny)}" dy="0.35em" font-size="{_n(h / 0.7)}"{rot_attr}>{d["text"]}</text></g>'
        )

    # El banner de Línea, arriba al centro, mientras se levanta la primera estancia
    bw = 8.2
    full = f'{room0["w"]:.2f}'.replace(".", dec)
    out.append(_banner(W / 2 - bw / 2, -0.1, bw, full))

    out.append(_style())
    out.append("</svg>")
    return "".join(out)


def _style() -> str:
    """CSS del plano: aspecto y tiempos. Va dentro del SVG para que el plano sea una pieza."""
    rules = [
        ".plan{display:block;width:100%;height:auto;overflow:visible}",
        # el grosor del plano solo para el plano: el banner lleva el suyo en sus atributos
        f".plan path{{fill:none}}.plan .w0 path,.plan .w path,.plan .o path,.plan .dim path,.plan .trace{{stroke-width:{_n(LW)}}}",
        ".plan .w path,.plan .w0 path,.plan .trace{stroke-linecap:square}",
        ".plan .o path{stroke-linecap:round}",
        ".plan .area-tool{fill:#B9EEF2;stroke:#14A6B8;stroke-width:%s;stroke-dasharray:%s %s;opacity:0}"
        % (_n(LW), _n(5 * APP_POINT), _n(3 * APP_POINT)),
        ".plan .lbl{fill:#FF0000;font-family:Arial,Helvetica,sans-serif;text-anchor:middle}",
        ".plan .dim path{stroke:#808080}",
        ".plan .dim text{fill:#808080;font-family:-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif;text-anchor:middle}",
        ".plan .trace{stroke:#000;stroke-dasharray:1 1;stroke-dashoffset:1;opacity:0}",
        ".plan .trace-glow{stroke:#1E7BEA;stroke-width:.14;opacity:0;filter:blur(.12px)}",
        ".plan .touch{opacity:0}",
        ".plan .touch-halo{fill:rgba(46,139,240,.3);stroke:rgba(46,139,240,.55);stroke-width:.04}",
        ".plan .touch-core{fill:#1E7BEA}",
        ".plan .banner-field{fill:#DDEBFF;stroke:#1E7BEA;stroke-width:0}",
        ".plan .banner-value{fill:#2F8CF5;font:52px -apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif;"
        "font-variant-numeric:tabular-nums;text-anchor:middle}",
        ".plan .line-banner{opacity:0}",
    ]
    # Sin animación (o sin soporte): el plano terminado
    rules.append(
        "@media (prefers-reduced-motion:reduce){.plan .trace,.plan .trace-glow,.plan .touch,.plan .area-tool,.plan .line-banner{display:none}}"
    )
    anim = [
        "@keyframes plan-draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}",
        "@keyframes plan-in{from{opacity:0}to{opacity:1}}",
        # el trazo a ojo avanza hasta 4,57, se para y el láser lo lleva a 5,20
        "@keyframes plan-trace{0%%{opacity:1;stroke-dashoffset:1}%s%%{stroke-dashoffset:%s}%s%%{stroke-dashoffset:%s}100%%{opacity:1;stroke-dashoffset:0}}"
        % (_n(80), _n(1 - 4.57 / 5.2), _n(92), _n(1 - 4.57 / 5.2)),
        "@keyframes plan-glow{0%{opacity:0}35%{opacity:.9}100%{opacity:0}}",
        # el dedo va con la punta del trazo (misma curva y mismo tiempo) y se va al llegar el láser
        "@keyframes plan-touch-move{from{transform:none}to{transform:translateX(var(--rough))}}",
        "@keyframes plan-touch-fade{0%{opacity:0}6%{opacity:1}82%{opacity:1}100%{opacity:0}}",
        "@keyframes plan-area{0%{opacity:0}20%{opacity:.85}75%{opacity:.85}100%{opacity:0}}",
        "@keyframes plan-banner{0%{opacity:0}12%{opacity:1}88%{opacity:1}100%{opacity:0}}",
        "@keyframes plan-flash{0%{fill:#DDEBFF;stroke-width:0}30%{fill:#6DB3FF;stroke-width:5}100%{fill:#DDEBFF;stroke-width:0}}",
        "@keyframes plan-beam{0%,100%{opacity:1}40%{opacity:.15}}",
    ]
    b0, b1 = T_TRACE - 0.35, T_HOUSE - 0.1
    timed = [
        f".plan .line-banner{{animation:plan-banner {_n(b1 - b0)}s ease-in-out {_n(b0)}s both}}",
        f".plan .banner-field{{animation:plan-flash .5s ease-out {_n(T_LASER)}s both}}",
        f".plan .banner-laser{{animation:plan-beam .25s ease-in-out {_n(T_LASER - 0.3)}s 2}}",
        f".plan .trace{{animation:plan-trace {_n(TRACE_LEN)}s cubic-bezier(.65,0,.35,1) {_n(T_TRACE)}s both}}",
        f".plan .trace-glow{{animation:plan-glow .55s ease-out {_n(T_LASER)}s both}}",
        f".plan .touch{{animation:plan-touch-move {_n(T_ROUGH - T_TRACE)}s cubic-bezier(.65,0,.35,1) {_n(T_TRACE)}s both,"
        f"plan-touch-fade {_n(T_LASER - T_TRACE)}s linear {_n(T_TRACE)}s both}}",
        f".plan .w0 path{{stroke-dasharray:1 1;animation:plan-draw .55s ease-in-out {_n(T_ROOM)}s both}}",
        f".plan .area-tool{{animation:plan-area 1.1s ease-in-out {_n(T_ROOM + 0.35)}s both}}",
        f".plan .lbl-first{{animation:plan-in .4s ease-out {_n(T_ROOM + 0.65)}s both}}",
        ".plan .w path{stroke-dasharray:1 1}",
    ]
    for b in range(BANDS):
        tw = T_HOUSE + HOUSE_SPAN * b / BANDS
        to = T_OPENINGS + 0.7 * b / BANDS
        timed.append(f".plan .w.b{b} path{{animation:plan-draw .5s ease-in-out {_n(tw)}s both}}")
        timed.append(f".plan .o.b{b}{{animation:plan-in .3s ease-out {_n(to)}s both}}")
    for i in range(10):
        timed.append(f".plan .l{i}{{animation:plan-in .35s ease-out {_n(T_LABELS + 0.12 * i)}s both}}")
    for c in range(6):
        timed.append(f".plan .dim.c{c}{{animation:plan-in .35s ease-out {_n(T_DIMS + 0.2 * c)}s both}}")
    rules.append("@media (prefers-reduced-motion:no-preference){" + "".join(anim + timed) + "}")
    return "<style>" + "".join(rules) + "</style>"


if __name__ == "__main__":
    print(render(sys.argv[1] if len(sys.argv) > 1 else "en"))
