"""转正述职 deck 的 SVG 组件库。每页画布 1600×900；p 是本页 id 前缀，同一文件内不得重复。
用法：import sys; sys.path.insert(0, "<skill>/scripts"); from svgkit import *
"""
import pathlib, re


BR, BRI, BRP, BRL = "#00B8B8", "#009C9C", "#E5F8F8", "#CFEDED"
T1, T2, T3 = "#0A0E19", "#6C6E75", "#A9ABAE"
BG2, ST, GR = "#F3F5F6", "#E6E7E8", "#DDDFE2"
RED, REDP = "#F7415F", "#FEEFF2"


def tw(t, size, ls=0):
    return sum(size if ord(c) > 255 else size * 0.58 for c in t) + ls * len(t)


def defs(p):
    return f'''<defs>
<linearGradient id="{p}-hero" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E5F8F8"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
<linearGradient id="{p}-core" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1CCACA"/><stop offset="1" stop-color="#009C9C"/></linearGradient>
<linearGradient id="{p}-area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#00B8B8" stop-opacity=".26"/><stop offset="1" stop-color="#00B8B8" stop-opacity="0"/></linearGradient>
<pattern id="{p}-dots" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.6" fill="#FFFFFF" fill-opacity=".18"/></pattern>
</defs>'''


def star(p, done="", cur=""):
    s = ""
    for i, L in enumerate("STAR"):
        x = 1312 + i * 44
        if L in cur:
            s += f'<rect x="{x}" y="72" width="36" height="36" rx="8" fill="url(#{p}-core)"/><text x="{x+18}" y="97" font-size="18" font-weight="700" fill="#FFFFFF" text-anchor="middle">{L}</text>'
        elif L in done:
            s += f'<rect x="{x}" y="72" width="36" height="36" rx="8" fill="{BRP}"/><text x="{x+18}" y="97" font-size="18" font-weight="700" fill="{BRI}" text-anchor="middle">{L}</text>'
        else:
            s += f'<rect x="{x}" y="72" width="36" height="36" rx="8" fill="{BG2}"/><text x="{x+18}" y="97" font-size="18" font-weight="700" fill="{T3}" text-anchor="middle">{L}</text>'
    return s


def head(p, tag, title, sub, done="", cur=""):
    w = round(tw(tag, 20, 2) + 40)
    return (defs(p) + f'<rect width="1600" height="300" fill="url(#{p}-hero)"/>'
            f'<rect x="120" y="70" width="{w}" height="40" rx="6" fill="{BRP}"/>'
            f'<text x="{120 + w / 2}" y="97" font-size="20" font-weight="700" fill="{BRI}" text-anchor="middle" letter-spacing="2">{tag}</text>'
            f'<text x="118" y="182" font-size="48" font-weight="700" fill="{T1}">{title}<tspan dx="24" font-size="24" font-weight="400" fill="{T2}">{sub}</tspan></text>'
            + star(p, done, cur))


def foot(n):
    return (f'<line x1="120" y1="822" x2="1480" y2="822" stroke="{ST}" stroke-width="1.5"/>'
            f'<text x="120" y="860" font-size="18" fill="{T3}" letter-spacing="1">转正述职</text>'
            f'<text x="1480" y="860" font-size="18" font-weight="700" fill="{T3}" text-anchor="end">{n}</text>')


def label(x, y, t):
    return (f'<rect x="{x}" y="{y}" width="4" height="24" rx="2" fill="{BR}"/>'
            f'<text x="{x + 16}" y="{y + 20}" font-size="22" font-weight="700" fill="{T1}">{t}</text>')


def harrow(x1, y, x2, c=BR):
    return (f'<line x1="{x1}" y1="{y}" x2="{x2 - 2}" y2="{y}" stroke="{c}" stroke-width="2.5" stroke-linecap="round"/>'
            f'<path d="M{x2 - 9} {y - 7} L{x2} {y} L{x2 - 9} {y + 7}" fill="none" stroke="{c}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')


def chev(x, y, c=T3):
    return f'<path d="M{x - 4} {y - 7} L{x + 4} {y} L{x - 4} {y + 7}" fill="none" stroke="{c}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'


def tband(p, y, parts, chips):
    s = (f'<rect x="120" y="{y}" width="1360" height="150" rx="18" fill="{BRP}" stroke="{BRL}" stroke-width="1.5"/>'
         f'<rect x="152" y="{y + 47}" width="56" height="56" rx="12" fill="url(#{p}-core)"/>'
         f'<text x="180" y="{y + 87}" font-size="32" font-weight="700" fill="#FFFFFF" text-anchor="middle">T</text>'
         f'<text x="232" y="{y + 60}" font-size="20" fill="{T2}" letter-spacing="2">任务目标</text>'
         f'<text x="232" y="{y + 108}" font-size="32" font-weight="700" fill="{T1}">')
    for t, c in parts:
        s += f'<tspan fill="{c}">{t}</tspan>'
    s += '</text>'
    x = 1448
    for c in reversed(chips):
        w = round(tw(c, 20) + 40)
        x -= w
        s += (f'<rect x="{x}" y="{y + 53}" width="{w}" height="44" rx="22" fill="#FFFFFF" stroke="{BRL}" stroke-width="1.5"/>'
              f'<text x="{x + w / 2}" y="{y + 82}" font-size="20" font-weight="700" fill="{BRI}" text-anchor="middle">{c}</text>')
        x -= 12
    return s


GOAL = [("将 ", T1), ("XX 环节", BRI), (" 的耗时从 ", T1), ("XX h", RED), (" 缩短到 ", T1), ("XX h", BRI)]



def svg(body):
    return f"<svg viewBox=\"0 0 1600 900\" xmlns=\"http://www.w3.org/2000/svg\">\n{body}\n</svg>"


OR, ORP, ORL = "#FF9728", "#FFF6EC", "#FFE2C2"


def head_ns(p, tag, title, sub):
    w = round(tw(tag, 20, 2) + 40)
    return (defs(p) + f'<rect width="1600" height="300" fill="url(#{p}-hero)"/>'
            f'<rect x="120" y="70" width="{w}" height="40" rx="6" fill="{BRP}"/>'
            f'<text x="{120 + w / 2}" y="97" font-size="20" font-weight="700" fill="{BRI}" text-anchor="middle" letter-spacing="2">{tag}</text>'
            f'<text x="118" y="182" font-size="48" font-weight="700" fill="{T1}">{title}<tspan dx="24" font-size="24" font-weight="400" fill="{T2}">{sub}</tspan></text>')


def pill(x, y, t, fg, bg):
    w = round(tw(t, 18) + 32)
    return (f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="17" fill="{bg}"/>'
            f'<text x="{x + w / 2}" y="{y + 23}" font-size="18" font-weight="700" fill="{fg}" text-anchor="middle">{t}</text>')


def rpill(xr, y, t, fg, bg, size=16):
    w = round(tw(t, size) + 26)
    return (f'<rect x="{xr - w}" y="{y}" width="{w}" height="30" rx="15" fill="{bg}"/>'
            f'<text x="{xr - w / 2}" y="{y + 20}" font-size="{size}" font-weight="700" fill="{fg}" text-anchor="middle">{t}</text>')




def arc_arrow(p, x1, y1, x2, y2, bend=-50, label_text=None, c1=None, c2=None):
    """渐变弧线箭头：起点淡、终点实，箭头尖跟随切线方向。bend 为负时向上拱。
    c1、c2 可直接指定三次贝塞尔控制点。用户认可的第 14 页箭头为
    arc_arrow(p, 520, 464, 864, 387, c1=(620, 410), c2=(760, 380), label_text="下一阶段")。
    """
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + bend
    c1 = c1 or (x1 + (mx - x1) * 0.9, y1 + (my - y1) * 1.2)
    c2 = c2 or (x2 - (x2 - mx) * 0.9, y2 + (my - y2) * 0.4)
    s = (f'<defs><linearGradient id="{p}-ag" gradientUnits="userSpaceOnUse" x1="{x1}" y1="0" x2="{x2}" y2="0">'
         f'<stop offset="0" stop-color="{BR}" stop-opacity=".2"/><stop offset="1" stop-color="{BR}"/></linearGradient>'
         f'<marker id="{p}-am" viewBox="0 0 12 12" refX="6" refY="6" markerWidth="18" markerHeight="18" markerUnits="userSpaceOnUse" orient="auto">'
         f'<path d="M1 1.5 L11 6 L1 10.5 Q3.5 6 1 1.5 Z" fill="{BR}"/></marker></defs>'
         f'<circle cx="{x1}" cy="{y1}" r="9" fill="{BR}" fill-opacity=".15"/><circle cx="{x1}" cy="{y1}" r="4.5" fill="{BR}" fill-opacity=".5"/>'
         f'<path d="M{x1} {y1} C{c1[0]:.0f} {c1[1]:.0f} {c2[0]:.0f} {c2[1]:.0f} {x2} {y2}" fill="none" stroke="url(#{p}-ag)" '
         f'stroke-width="3.5" stroke-linecap="round" marker-end="url(#{p}-am)"/>')
    if label_text:
        w = round(tw(label_text, 16) + 28)
        lx, ly = (x1 + 3 * c1[0] + 3 * c2[0] + x2) / 8, (y1 + 3 * c1[1] + 3 * c2[1] + y2) / 8
        s += (f'<rect x="{lx - w / 2:.0f}" y="{ly - 16:.0f}" width="{w}" height="32" rx="16" fill="#FFFFFF" stroke="{BRL}" stroke-width="1.5"/>'
              f'<text x="{lx:.0f}" y="{ly + 5:.0f}" font-size="16" font-weight="700" fill="{BRI}" text-anchor="middle">{label_text}</text>')
    return s
