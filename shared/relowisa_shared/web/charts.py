import html
import json
import math

from .template_kit import t

SLOTS = 8
SEGMENT_CHAR = 6.8


def esc(value):
    return html.escape(str(value), quote=True)


def tip(title, rows=(), note=""):
    return esc(
        json.dumps({"t": str(title), "r": [[str(n), str(v), s] for n, v, s in rows], "n": str(note or "")}, ensure_ascii=False)
    )


def fattr(*pairs):
    pairs = [(f, v) for f, v in pairs if f and v not in (None, "")]
    return f' data-f="{esc("|".join(f"{f}:{v}" for f, v in pairs))}"' if pairs else ""


def _nice(maximum):
    if maximum <= 0:
        return 1.0
    step = 10 ** (len(str(int(maximum))) - 1)
    for mult in (1, 2, 2.5, 5, 10):
        if step * mult >= maximum:
            return step * mult
    return step * 10


def _short(v):
    return f"{v:,.0f}"


def _top_round(x, y, w, h, r):
    r = max(0.0, min(r, w / 2, h))
    return (
        f"M{x:.1f},{y + h:.1f} L{x:.1f},{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f} "
        f"L{x + w - r:.1f},{y:.1f} Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f} L{x + w:.1f},{y + h:.1f} Z"
    )


def combo_svg(
    labels,
    bars,
    line=None,
    width=1000,
    height=300,
    fmt=_short,
    line_shared=False,
    line_name="",
    titles=None,
    cat_f=None,
    notes=None,
    y_title="",
    fmt_right=None,
    y2_title="",
):
    left, right, top, bottom = 56, (14 if (line_shared or not line) else 56), 22, 34
    fmt_right = fmt_right or fmt
    w, h = width - left - right, height - top - bottom
    n = max(len(labels), 1)
    line_vals = list(line[1]) if line else []
    left_max = _nice(max([v for _, vals, _ in bars for v in vals] + (line_vals if line and line_shared else []) + [0]))
    right_max = left_max if (line_shared or not line) else _nice(max(line_vals + [0]))
    group = w / n
    bar_w = max(2.0, min(30.0, group * 0.78 / max(len(bars), 1)))
    out = [f'<svg class="chart" viewBox="0 0 {width} {height}" role="img" preserveAspectRatio="xMidYMid meet">']
    if y_title:
        out.append(f'<text class="ch-axis ch-ytitle" x="4" y="10">{esc(y_title)}</text>')
    for i in range(5):
        y = top + h - h * i / 4
        out.append(f'<line class="ch-grid" x1="{left}" x2="{left + w}" y1="{y:.1f}" y2="{y:.1f}"/>')
        out.append(f'<text class="ch-axis" x="{left - 8}" y="{y + 4:.1f}" text-anchor="end">{fmt(left_max * i / 4)}</text>')
        if line and not line_shared:
            out.append(f'<text class="ch-axis" x="{left + w + 8}" y="{y + 4:.1f}">{fmt_right(right_max * i / 4)}</text>')
    if y2_title and line and not line_shared:
        out.append(f'<text class="ch-axis ch-ytitle" x="{left + w + 8}" y="10">{esc(y2_title)}</text>')
    out.append(f'<line class="ch-base" x1="{left}" x2="{left + w}" y1="{top + h}" y2="{top + h}"/>')
    every = max(1, -(-n // 14)) if any(len(str(l)) > 3 for l in labels) else max(1, n // 16)
    show_values = bar_w >= 17
    for i, label in enumerate(labels):
        cx = left + group * i + group / 2
        if i % every == 0:
            out.append(f'<text class="ch-axis" x="{cx:.1f}" y="{top + h + 17}" text-anchor="middle">{esc(label)}</text>')
        rows = [(name, fmt(vals[i] if i < len(vals) else 0), slot) for name, vals, slot in bars]
        if line:
            rows.append((line_name or line[0], fmt(line_vals[i] if i < len(line_vals) else 0), "line"))
        field = list(cat_f[i]) if cat_f and i < len(cat_f) else []
        title = titles[i] if titles else label
        note = notes[i] if notes and i < len(notes) else ""
        out.append(
            f'<g class="mk cat" tabindex="0" data-tip="{tip(title, rows, note)}"{fattr(*field)}>'
            f'<rect class="hit" x="{left + group * i:.1f}" y="{top}" width="{group:.1f}" height="{h}"/>'
        )
        line_y = top + h - h * line_vals[i] / right_max if line and i < len(line_vals) and line_vals[i] else None
        for j, (name, vals, slot) in enumerate(bars):
            v = vals[i] if i < len(vals) else 0
            if not v:
                continue
            bh = max(1.0, h * v / left_max)
            x = cx - bar_w * len(bars) / 2 + j * bar_w
            out.append(f'<path class="bar s{slot % SLOTS}" d="{_top_round(x + 0.5, top + h - bh, max(bar_w - 1.5, 1), bh, 4)}"/>')
            if show_values and len(bars) <= 2:
                out.append(
                    f'<text class="ch-val" x="{x + (bar_w - 1) / 2:.1f}" y="{_clear_of(top + h - bh - 4, line_y, 10.0):.1f}" '
                    f'text-anchor="middle">{fmt(v)}</text>'
                )
        out.append("</g>")
    if line and any(line_vals):
        pts = [(left + group * i + group / 2, top + h - h * (v or 0) / right_max, v) for i, v in enumerate(line_vals)]
        out.append('<polyline class="ch-line" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in pts) + '"/>')
        if n <= 40:
            out.extend(f'<circle class="ch-dot" cx="{x:.1f}" cy="{y:.1f}" r="3"/>' for x, y, v in pts if v)
    out.append("</svg>")
    return "".join(out)


def _tip_label(x, y, text, rotate, cls="ch-val"):
    if rotate:
        return (f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" transform="rotate(-90 {x:.1f} {y:.1f})" '
                f'dominant-baseline="central">{esc(text)}</text>')
    return f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" text-anchor="middle">{esc(text)}</text>'


def _clear_of(y, line_y, extent):
    if line_y is None or not y - extent - 5 <= line_y <= y + 5:
        return y
    return line_y - 6


def _block(x, y, w, h):
    return f"M{x:.1f},{y + h:.1f} L{x:.1f},{y:.1f} L{x + w:.1f},{y:.1f} L{x + w:.1f},{y + h:.1f} Z"


def _segment_label(x, y, w, h, text):
    extent = len(text) * SEGMENT_CHAR
    cx, cy = x + w / 2, y + h / 2
    if extent <= w - 2 and h >= 13:
        return (f'<text class="ch-seg" x="{cx:.1f}" y="{cy:.1f}" text-anchor="middle" '
                f'dominant-baseline="central">{esc(text)}</text>')
    if extent <= h - 6 and w >= 11:
        return (f'<text class="ch-seg" x="{cx:.1f}" y="{cy:.1f}" text-anchor="middle" dominant-baseline="central" '
                f'transform="rotate(-90 {cx:.1f} {cy:.1f})">{esc(text)}</text>')
    return ""


def share_text(value, goal):
    return f"{value / goal * 100:.0f}%"


def _segment_tip(name, value, goal, slot, fmt, hint):
    title, total_name, share = hint
    rows = [(total_name, fmt(value), slot)]
    if not goal:
        return tip(f"{name} · {title}", rows, share[2])
    rows.extend(((share[1], fmt(goal), "line"), (share[0], share_text(value, goal), None)))
    return tip(f"{name} · {title}", rows)


def stacked_svg(
    labels,
    stacks,
    side=None,
    line=None,
    width=1000,
    height=320,
    fmt=_short,
    titles=None,
    cat_f=None,
    notes=None,
    y_title="",
    total_name="Total",
    today=None,
    share=None,
    inside=False,
):
    left, right, top, bottom = 56, 14, 22, 34
    w, h = width - left - right, height - top - bottom
    n = max(len(labels), 1)

    def at(values, i):
        return values[i] if i < len(values) else 0

    sums = [sum(at(vals, i) for _, vals, _ in stacks) for i in range(n)]
    sides = list(side[1]) if side else []
    line_vals = list(line[1]) if line else []
    group = w / n
    stack_w = max(3.0, min(30.0, group * (0.56 if side else 0.7)))
    side_w = max(2.0, min(14.0, group * 0.24)) if side else 0.0
    shown = [fmt(v) for v in sums + sides if v]
    rotate = any(len(text) * 6.2 > group * 0.92 for text in shown)
    top_val = _nice(max(sums + sides + line_vals + [0]) * (1.18 if rotate else 1.1))
    has_goal = any(at(line_vals, i) for i in range(n))
    goal_ys = [top + h - h * at(line_vals, i) / top_val for i in range(n)]
    run = 0.0
    out = [f'<svg class="chart" viewBox="0 0 {width} {height}" role="img" preserveAspectRatio="xMidYMid meet">']
    if y_title:
        out.append(f'<text class="ch-axis ch-ytitle" x="4" y="10">{esc(y_title)}</text>')
    for i in range(5):
        y = top + h - h * i / 4
        out.append(f'<line class="ch-grid" x1="{left}" x2="{left + w}" y1="{y:.1f}" y2="{y:.1f}"/>')
        out.append(f'<text class="ch-axis" x="{left - 8}" y="{y + 4:.1f}" text-anchor="end">{fmt(top_val * i / 4)}</text>')
    out.append(f'<line class="ch-base" x1="{left}" x2="{left + w}" y1="{top + h}" y2="{top + h}"/>')
    out.append(_today_band(today, n, left, group, top, h))
    every = max(1, -(-n // 14)) if any(len(str(label)) > 3 for label in labels) else max(1, n // 16)
    for i, label in enumerate(labels):
        cx = left + group * i + group / 2
        if i % every == 0:
            out.append(f'<text class="ch-axis" x="{cx:.1f}" y="{top + h + 17}" text-anchor="middle">{esc(label)}</text>')
        goal = at(line_vals, i) if share else 0
        rows = [(name, fmt(at(vals, i)) + (f" · {share_text(at(vals, i), goal)}" if goal else ""), slot)
                for name, vals, slot in stacks]
        rows.append((total_name, fmt(sums[i]) + (f" · {share_text(sums[i], goal)}" if goal else ""), None))
        if side:
            rows.append((side[0], fmt(at(sides, i)), side[2]))
        if line and at(line_vals, i):
            rows.append((line[0], fmt(at(line_vals, i)), "line"))
        field = list(cat_f[i]) if cat_f and i < len(cat_f) else []
        title = titles[i] if titles else label
        note = notes[i] if notes and i < len(notes) else ""
        out.append(
            f'<g class="mk cat" tabindex="0" data-tip="{tip(title, rows, note)}"{fattr(*field)}>'
            f'<rect class="hit" x="{left + group * i:.1f}" y="{top}" width="{group:.1f}" height="{h}"/>'
        )
        x0 = cx - (stack_w + (side_w + 1 if side else 0)) / 2
        last = max((j for j, (_, vals, _) in enumerate(stacks) if at(vals, i)), default=-1)
        base = 0.0
        inner = []
        for j, (name, vals, slot) in enumerate(stacks):
            v = at(vals, i)
            if not v:
                continue
            bh = max(1.0, h * v / top_val)
            y = top + h - (base + v) * h / top_val
            base += v
            d = _top_round(x0, y, stack_w - 1, bh, 4) if j == last else _block(x0, y, stack_w - 1, bh)
            hint = (f' data-tip="{_segment_tip(name, v, goal, slot, fmt, (title, total_name, share))}"'
                    if share else "")
            out.append(f'<path class="bar s{slot % SLOTS}" d="{d}"{hint}/>')
            if inside:
                inner.append(_segment_label(x0, y, stack_w - 1, bh, fmt(v)))
        out.extend(label for label in inner if label)
        texts = []
        if sums[i]:
            texts.append((x0 + (stack_w - 1) / 2, top + h - sums[i] * h / top_val - 4, fmt(sums[i]), "ch-val"))
        if side and at(sides, i):
            sx, sh = x0 + stack_w + 1, max(1.0, h * at(sides, i) / top_val)
            out.append(f'<path class="bar s{side[2] % SLOTS}" d="{_top_round(sx, top + h - sh, side_w - 1, sh, 3)}"/>')
            texts.append((sx + (side_w - 1) / 2, top + h - sh - 4, fmt(at(sides, i)), "ch-val ch-val-side"))
        goal_y = goal_ys[i] if at(line_vals, i) else None
        if has_goal and n > 1:
            pts = [(cx, goal_ys[i])]
            if i:
                pts.insert(0, (cx - group / 2, (goal_ys[i] + goal_ys[i - 1]) / 2))
            if i + 1 < n:
                pts.append((cx + group / 2, (goal_ys[i] + goal_ys[i + 1]) / 2))
            out.append('<path class="ch-line" d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
                       + f'" stroke-dashoffset="{run:.1f}"/>')
            run += sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
        if goal_y is not None and n <= 40:
            out.append(f'<circle class="ch-dot" cx="{cx:.1f}" cy="{goal_y:.1f}" r="3"/>')
        for lx, ly, text, cls in texts:
            out.append(_tip_label(lx, _clear_of(ly, goal_y, len(text) * 6.2 if rotate else 10.0), text, rotate, cls))
        out.append("</g>")
    out.append("</svg>")
    return "".join(out)


def _today_band(today, n, left, group, top, h):
    if today is None or not 0 <= today < n:
        return ""
    return f'<rect class="ch-today" x="{left + group * today:.1f}" y="{top}" width="{group:.1f}" height="{h}"/>'


def grouped_svg(
    labels,
    series,
    side_slot=1,
    width=1000,
    height=320,
    fmt=_short,
    titles=None,
    cat_f=None,
    y_title="",
    names=("Non-conforming", "Goal", "of the goal"),
    today=None,
):
    left, right, top, bottom = 56, 14, 22, 34
    w, h = width - left - right, height - top - bottom
    n = max(len(labels), 1)
    k = max(len(series), 1)
    nc_name, goal_name, of_goal = names

    def at(values, i):
        return values[i] if i < len(values) else 0

    group = w / n
    span = group * 0.86
    cell = span / k
    side_w = max(1.5, min(9.0, cell * 0.28))
    bar_w = max(2.0, min(26.0, cell - side_w - 2.0))
    shown = [fmt(v) for _name, good, nc, _goal, _slot in series for v in list(good) + list(nc) if v]
    rotate = any(len(text) * 6.2 > cell * 0.95 for text in shown)
    peak = max([v for _name, good, nc, goal, _slot in series for v in list(good) + list(nc) + list(goal)] + [0])
    top_val = _nice(peak * (1.18 if rotate else 1.1))

    def x_of(i, j):
        return left + group * i + (group - span) / 2 + j * cell + (cell - bar_w - side_w - 1) / 2

    out = [f'<svg class="chart" viewBox="0 0 {width} {height}" role="img" preserveAspectRatio="xMidYMid meet">']
    if y_title:
        out.append(f'<text class="ch-axis ch-ytitle" x="4" y="10">{esc(y_title)}</text>')
    for i in range(5):
        y = top + h - h * i / 4
        out.append(f'<line class="ch-grid" x1="{left}" x2="{left + w}" y1="{y:.1f}" y2="{y:.1f}"/>')
        out.append(f'<text class="ch-axis" x="{left - 8}" y="{y + 4:.1f}" text-anchor="end">{fmt(top_val * i / 4)}</text>')
    out.append(f'<line class="ch-base" x1="{left}" x2="{left + w}" y1="{top + h}" y2="{top + h}"/>')
    out.append(_today_band(today, n, left, group, top, h))
    every = max(1, -(-n // 14)) if any(len(str(label)) > 3 for label in labels) else max(1, n // 16)
    texts = []
    for i, label in enumerate(labels):
        cx = left + group * i + group / 2
        if i % every == 0:
            out.append(f'<text class="ch-axis" x="{cx:.1f}" y="{top + h + 17}" text-anchor="middle">{esc(label)}</text>')
        rows, notes = [], []
        for name, good, nc, goal, slot in series:
            rows.append((name, fmt(at(good, i)), slot % SLOTS))
            rows.append((f"{name} · {nc_name}", fmt(at(nc, i)), side_slot % SLOTS))
            if at(goal, i):
                rows.append((f"{name} · {goal_name}", fmt(at(goal, i)), f"line:{slot % SLOTS}"))
                notes.append(f"{name}: {at(good, i) / at(goal, i) * 100:.0f}% {of_goal}")
        field = list(cat_f[i]) if cat_f and i < len(cat_f) else []
        title = titles[i] if titles else label
        out.append(
            f'<g class="mk cat" tabindex="0" data-tip="{tip(title, rows, " · ".join(notes))}"{fattr(*field)}>'
            f'<rect class="hit" x="{left + group * i:.1f}" y="{top}" width="{group:.1f}" height="{h}"/>'
        )
        for j, (_name, good, nc, _goal, slot) in enumerate(series):
            x = x_of(i, j)
            if at(good, i):
                bh = max(1.0, h * at(good, i) / top_val)
                out.append(f'<path class="bar s{slot % SLOTS}" d="{_top_round(x, top + h - bh, bar_w, bh, 3)}"/>')
                texts.append((x + bar_w / 2, top + h - bh - 4, fmt(at(good, i)), "ch-val", (j, i)))
            if at(nc, i):
                sx, sh = x + bar_w + 1, max(1.0, h * at(nc, i) / top_val)
                out.append(f'<path class="bar s{side_slot % SLOTS}" d="{_top_round(sx, top + h - sh, side_w, sh, 2)}"/>')
                texts.append((sx + side_w / 2, top + h - sh - 4, fmt(at(nc, i)), "ch-val ch-val-side", (j, i)))
        out.append("</g>")
    goal_ys = {}
    for j, (_name, _good, _nc, goal, slot) in enumerate(series):
        if not any(at(goal, i) for i in range(n)):
            continue
        pts = [(x_of(i, j) + bar_w / 2, top + h - h * at(goal, i) / top_val) for i in range(n)]
        goal_ys.update({(j, i): pts[i][1] for i in range(n) if at(goal, i)})
        if n > 1:
            out.append(f'<path class="ch-line s{slot % SLOTS}" d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
                       + f'" stroke-dashoffset="{j * 5}"/>')
        if n <= 40:
            out.extend(f'<circle class="ch-dot s{slot % SLOTS}" cx="{x:.1f}" cy="{y:.1f}" r="3"/>'
                       for i, (x, y) in enumerate(pts) if at(goal, i))
    for lx, ly, text, cls, key in texts:
        out.append(_tip_label(lx, _clear_of(ly, goal_ys.get(key), len(text) * 6.2 if rotate else 10.0), text, rotate,
                              cls))
    out.append("</svg>")
    return "".join(out)


def bars_svg(
    labels, series, stacked=False, width=1000, height=280, fmt=_short, series_f=None, cat_f=None, titles=None, y_title=""
):
    left, top, bottom = 56, 22, 32
    w, h = width - left - 12, height - top - bottom
    n = max(len(labels), 1)
    m = len(series)
    sums = [sum((vals[i] if i < len(vals) else 0) for _, vals in series) for i in range(n)]
    maxima = sums if stacked else [max([(vals[i] if i < len(vals) else 0) for _, vals in series] + [0]) for i in range(n)]
    top_val = _nice(max(maxima + [0]))
    group = w / n
    bar_w = min(34.0, group * 0.66) if stacked else max(3.0, min(26.0, group * 0.8 / max(m, 1)))
    out = [f'<svg class="chart" viewBox="0 0 {width} {height}" role="img">']
    if y_title:
        out.append(f'<text class="ch-axis ch-ytitle" x="4" y="10">{esc(y_title)}</text>')
    for i in range(5):
        y = top + h - h * i / 4
        out.append(f'<line class="ch-grid" x1="{left}" x2="{left + w}" y1="{y:.1f}" y2="{y:.1f}"/>')
        out.append(f'<text class="ch-axis" x="{left - 8}" y="{y + 4:.1f}" text-anchor="end">{fmt(top_val * i / 4)}</text>')
    out.append(f'<line class="ch-base" x1="{left}" x2="{left + w}" y1="{top + h}" y2="{top + h}"/>')
    for i, label in enumerate(labels):
        cx = left + group * i + group / 2
        out.append(f'<text class="ch-axis" x="{cx:.1f}" y="{top + h + 17}" text-anchor="middle">{esc(label)}</text>')
        base = 0.0
        last = max((j for j, (_, vals) in enumerate(series) if (vals[i] if i < len(vals) else 0)), default=-1)
        title = titles[i] if titles else label
        for j, (name, vals) in enumerate(series):
            v = vals[i] if i < len(vals) else 0
            if not v:
                continue
            bh = max(1.0, h * v / top_val)
            if stacked:
                x, y = cx - bar_w / 2, top + h - (base + v) * h / top_val
                base += v
                gap = 1.0
            else:
                x, y, gap = cx - bar_w * m / 2 + j * bar_w, top + h - bh, 1.5
            rows = [(name, fmt(v), j % SLOTS)]
            note = ""
            if stacked and sums[i]:
                rows.append((t("Total"), fmt(sums[i]), None))
                note = f"{v / sums[i] * 100:.0f}% " + t("of the total")
            elif not stacked:
                total_series = sum(series[j][1][k] if k < len(series[j][1]) else 0 for k in range(n))
                if total_series:
                    note = f"{v / total_series * 100:.0f}% " + t("of the series total")
            pairs = []
            if series_f:
                pairs.append((series_f[0], series_f[1][j]))
            if cat_f:
                pairs.append((cat_f[0], cat_f[1][i]))
            d = (
                _top_round(x, y, max(bar_w - gap, 1), bh, 4)
                if (not stacked or j == last)
                else f"M{x:.1f},{y + bh:.1f} L{x:.1f},{y:.1f} L{x + max(bar_w - gap, 1):.1f},{y:.1f} "
                f"L{x + max(bar_w - gap, 1):.1f},{y + bh:.1f} Z"
            )
            out.append(
                f'<path class="mk bar s{j % SLOTS}" tabindex="0" d="{d}" '
                f'data-tip="{tip(f"{title} · {name}", rows, note)}"{fattr(*pairs)}/>'
            )
        if stacked and sums[i] and group >= 30:
            out.append(
                f'<text class="ch-val" x="{cx:.1f}" y="{top + h - sums[i] * h / top_val - 5:.1f}" '
                f'text-anchor="middle">{fmt(sums[i])}</text>'
            )
    out.append("</svg>")
    return "".join(out)


def _arc(cx, cy, r_out, r_in, a0, a1):
    large = 1 if (a1 - a0) > math.pi else 0
    p = lambda r, a: (cx + r * math.cos(a), cy + r * math.sin(a))
    x0, y0 = p(r_out, a0)
    x1, y1 = p(r_out, a1)
    x2, y2 = p(r_in, a1)
    x3, y3 = p(r_in, a0)
    return (
        f"M{x0:.2f},{y0:.2f} A{r_out},{r_out} 0 {large} 1 {x1:.2f},{y1:.2f} "
        f"L{x2:.2f},{y2:.2f} A{r_in},{r_in} 0 {large} 0 {x3:.2f},{y3:.2f} Z"
    )


def donut_block(
    parts,
    fmt=_short,
    field="",
    total_label="Total",
    item_label="items",
    top=7,
    details=None,
    detail_names=(),
    table_head=None,
    value_label="Demand",
):
    parts = [(k, l, v) for k, l, v in parts if v and v > 0]
    total = sum(v for _, _, v in parts)
    if not total:
        return ""
    shown, rest = parts[:top], parts[top:]
    slices = [(k, l, v, i) for i, (k, l, v) in enumerate(shown)]
    if rest:
        slices.append(("__other__", t("Others"), sum(v for _, _, v in rest), None))
    cx = cy = 120
    out = ['<svg class="donut" viewBox="0 0 240 240" role="img">']
    angle = -math.pi / 2
    gap = 0.02 if len(slices) > 1 else 0
    for key, label, v, slot in slices:
        frac = v / total
        a1 = angle + 2 * math.pi * frac
        rows = [(t(value_label), fmt(v), slot)]
        rows += [(n, fmt(x), None) for n, x in (details or {}).get(key, [])]
        note = f"{frac * 100:.1f}% " + t("of the total")
        if key == "__other__":
            note += f" · {len(rest)} {t(item_label)}"
        a_start, a_end = angle + gap / 2, min(a1 - gap / 2, angle + 2 * math.pi * 0.9999)
        cls = f"s{slot}" if slot is not None else "so"
        pair = fattr((field, key)) if key != "__other__" else ""
        path = (
            f'<path class="mk slice {cls}" tabindex="0" d="{_arc(cx, cy, 112, 70, a_start, a_end)}" data-k="{esc(key)}" '
            f'data-tip="{tip(label, rows, note)}"{pair}/>'
        )
        out.append(path)
        if frac >= 0.07:
            mid = (angle + a1) / 2
            out.append(
                f'<text class="ch-pct" x="{cx + 91 * math.cos(mid):.1f}" y="{cy + 91 * math.sin(mid) + 4:.1f}" '
                f'text-anchor="middle">{frac * 100:.0f}%</text>'
            )
        angle = a1
    out.append(
        f'<text class="ch-big" x="{cx}" y="{cy + 2}" text-anchor="middle">{fmt(total)}</text>'
        f'<text class="ch-axis" x="{cx}" y="{cy + 20}" text-anchor="middle">{esc(t(total_label))}</text>'
        f'<text class="ch-axis" x="{cx}" y="{cy + 35}" text-anchor="middle">{len(parts)} {esc(t(item_label))}</text></svg>'
    )
    colour = {k: i for k, _, _, i in slices if i is not None}
    head = table_head or (t("Item"), t("Demand"))
    rows_html = []
    peak = max(v for _, _, v in parts)
    for k, label, v in parts:
        slot = colour.get(k)
        cls = f"s{slot}" if slot is not None else "so"
        pct = v / total * 100
        rows = [(t(value_label), fmt(v), slot)] + [(n, fmt(x), None) for n, x in (details or {}).get(k, [])]
        rows_html.append(
            f'<tr class="mk" tabindex="0" data-k="{esc(k)}" '
            f'data-tip="{tip(label, rows, f"{pct:.1f}% " + t("of the total"))}"{fattr((field, k))}>'
            f'<td><i class="sw {cls}"></i></td><td class="mono small">{esc(label)}</td><td class="num">{fmt(v)}</td>'
            f'<td class="num">{pct:.1f}%</td><td class="share">'
            f'<span class="{cls}" style="width:{v / peak * 100:.1f}%"></span></td></tr>'
        )
    table = (
        f'<div class="donut-table"><table class="data"><thead><tr><th></th><th>{esc(head[0])}</th>'
        f'<th class="num">{esc(head[1])}</th>'
        f'<th class="num">%</th><th></th></tr></thead><tbody>{"".join(rows_html)}</tbody></table></div>'
    )
    return f'<div class="donut-box"><div class="donut-chart">{"".join(out)}</div>{table}</div>'


def dial_svg(value, goal, fmt, title, rows, note="", field=()):
    goal_text = f"{t('OEE goal')} {fmt(goal) if goal else '—'}"
    return _dial(value, goal, 1.0, fmt, (title, rows, note, field), f"{title}: OEE {fmt(value)} · {goal_text}",
                 goal_text, ("0%", "100%"))


def pieces_dial_svg(value, target, maximum, fmt=_short):
    peak = max(maximum, target, value)
    title = t("Good pieces")
    rows = [(title, fmt(value), None), (t("Goal until yesterday"), fmt(target), None), (t("Total goal"), fmt(maximum), None)]
    note = (f"{value / target * 100:.0f}% " + t("of the goal until yesterday")) if target else ""
    goal_text = f"{t('Goal until yesterday')} {fmt(target) if target else '—'}"
    return _dial(value, target, peak or 1, fmt, (title, rows, note, ()), f"{title}: {fmt(value)} · {goal_text}",
                 goal_text, ("0", fmt(peak) if peak else "—"))


def _dial(value, goal, top, fmt, hint, label, sub, ends):
    title, rows, note, field = hint
    cx, cy, r = 100, 84, 66

    def point(frac, radius=r):
        a = math.pi * (1 - min(max(frac, 0.0), 1.0))
        return cx + radius * math.cos(a), cy - radius * math.sin(a)

    def arc(f0, f1, radius=r):
        x0, y0 = point(f0, radius)
        x1, y1 = point(f1, radius)
        return f"M{x0:.1f},{y0:.1f} A{radius},{radius} 0 0 1 {x1:.1f},{y1:.1f}"

    known = value is not None
    state = "plain" if not goal or not known else ("ok" if round(value, 3) >= round(goal, 3) else "low")
    level = value / top if known else 0.0
    mark = goal / top if goal else 0.0
    out = [f'<svg class="dial-svg" viewBox="0 0 200 134" role="img" aria-label="{esc(label)}">',
           f'<g class="{"mk dial-g" if field else "dial-g"}" tabindex="0" data-tip="{tip(title, rows, note)}"'
           f'{fattr(*field)}>', '<rect class="dial-hit" x="1" y="1" width="198" height="132" rx="8"/>',
           f'<path class="dial-track" d="{arc(0, 1)}"/>']
    if goal:
        out.append(f'<path class="dial-zone" d="{arc(mark, 1, r + 12)}"/>')
    if known and value > 0:
        out.append(f'<path class="dial-fill dial-{state}" d="{arc(0, level)}"/>')
    for k in range(5):
        x0, y0 = point(k / 4, r - 14)
        x1, y1 = point(k / 4, r - 10)
        out.append(f'<line class="dial-tick" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}"/>')
    if goal:
        x0, y0 = point(mark, r - 10)
        x1, y1 = point(mark, r + 15)
        out.append(f'<line class="dial-goal" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}"/>')
    if known:
        a = math.pi * (1 - min(max(level, 0.0), 1.0))
        tx, ty = point(level, r - 10)
        px, py = 3.2 * math.sin(a), 3.2 * math.cos(a)
        out.append(f'<path class="dial-needle" d="M{cx + px:.1f},{cy + py:.1f} L{tx:.1f},{ty:.1f} '
                   f'L{cx - px:.1f},{cy - py:.1f} Z"/>')
    out += [
        f'<circle class="dial-hub" cx="{cx}" cy="{cy}" r="5.5"/>',
        f'<text class="dial-end" x="{cx - r}" y="{cy + 15}" text-anchor="middle">{esc(ends[0])}</text>',
        f'<text class="dial-end" x="{cx + r}" y="{cy + 15}" text-anchor="middle">{esc(ends[1])}</text>',
        f'<text class="dial-value dial-{state}" x="{cx}" y="{cy + 29}" text-anchor="middle">{esc(fmt(value))}</text>',
        f'<text class="dial-sub" x="{cx}" y="{cy + 44}" text-anchor="middle">{esc(sub)}</text>',
        "</g></svg>",
    ]
    return "".join(out)
