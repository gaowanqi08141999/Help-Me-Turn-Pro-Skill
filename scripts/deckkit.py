#!/usr/bin/env python3
"""转正述职 deck 的维护工具。页码一律按放映顺序 1 起算（与右下角「n / 总数」一致）。

用法：
  deckkit.py list                      逐页列出标签、标题、剩余占位数
  deckkit.py texts N                   列出第 N 页全部可见文字（带序号，便于定位替换）
  deckkit.py placeholders              逐页列出仍是占位的文字
  deckkit.py extract N out.svg         导出第 N 页 SVG 到文件
  deckkit.py put N in.svg              用文件内容替换第 N 页 SVG（自动先备份）
  deckkit.py replace N 旧文字 新文字 [--nth K]
                                       只在第 N 页内替换 <text>/<tspan> 里的文字；
                                       旧文字出现多次时必须用 --nth 指定第几处（1 起算）
  deckkit.py insert AFTER svg文件 [--note "讲稿"]
                                       在第 AFTER 页之后插入新页（AFTER=0 表示放到最前）
  deckkit.py remove N                  删除第 N 页（自动先备份，须先征得用户同意）
  deckkit.py note N                    打印第 N 页讲稿
  deckkit.py setnote N "<b>本页回答</b>：……"  改第 N 页讲稿（自动先备份）
  deckkit.py backup 说明               备份到 archive/deck-时间-说明.html
  deckkit.py lint                      检查禁用写法与剩余占位
  deckkit.py shots [N ...] [--out DIR] 用本机 Chrome 无头截图（默认全部页）
  deckkit.py tw 文字 字号               估算文字宽度（px，中文按 1em、拉丁按 0.58em）
通用参数：--deck 路径（默认 ~/dev/zhuanzheng-deck/deck.html）
"""
import argparse, datetime, html, pathlib, re, shutil, subprocess, sys

DEFAULT = pathlib.Path.home() / "dev/zhuanzheng-deck/deck.html"
SEC = re.compile(r'(<section class="slide" data-i="\d+">\n)(.*?)(\n</section>)', re.S)
PH = ["XX", "占位", "MM", "X 周", "X 人", "第 X", "项目名称", "一句话", "标题", "名称", "xxx",
      "成果指标", "影响对象", "示例：", "模块的功能", "写明", "保留原文"]
PH_RE = re.compile(r"(输入|模块|步骤|方向|阶段|指标|优势|目标) \d|^M\d$")


def is_ph(t):
    return any(p in t for p in PH) or bool(PH_RE.search(t))
BANNED = [("——", "破折号"), ("不是", "可能是「不是……而是……」句式，需人工确认"),
          ("赋能", "空动词"), ("从而", "升华式连接词")]
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def tw(t, size):
    return sum(size if ord(c) > 255 else size * 0.58 for c in t)


def load(deck):
    s = deck.read_text()
    secs = list(SEC.finditer(s))
    if not secs:
        sys.exit("没有找到 <section class=\"slide\">，确认 deck 路径")
    return s, secs


def page(secs, n):
    if not 1 <= n <= len(secs):
        sys.exit(f"页码超出范围：1 到 {len(secs)}")
    return secs[n - 1]


def svg_of(body):
    return body[body.index("<svg"): body.index("</svg>") + 6]


def texts(svg):
    out = []
    for m in re.finditer(r"<text\b[^>]*>(.*?)</text>", svg, re.S):
        t = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
        if t:
            out.append(t)
    return out


def backup(deck, label):
    arch = deck.parent / "archive"
    arch.mkdir(exist_ok=True)
    ts = datetime.datetime.now().strftime("%m%d-%H%M%S")
    dst = arch / f"deck-{ts}-{label}.html"
    shutil.copy2(deck, dst)
    return dst


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd")
    ap.add_argument("args", nargs="*")
    ap.add_argument("--deck", default=str(DEFAULT))
    ap.add_argument("--nth", type=int)
    ap.add_argument("--out", default=None)
    ap.add_argument("--note", default="")
    a = ap.parse_args()
    deck = pathlib.Path(a.deck).expanduser().resolve()

    if a.cmd == "tw":
        print(round(tw(a.args[0], float(a.args[1])))); return
    s, secs = load(deck)

    if a.cmd == "list":
        for i, m in enumerate(secs, 1):
            ts = texts(svg_of(m.group(2)))
            ph = [t for t in ts if is_ph(t)]
            tag = ts[0] if ts else ""
            print(f"{i:>2}  {tag:<12}  占位 {len(ph):>2}  |  {' / '.join(ts[1:3])}")
    elif a.cmd == "texts":
        for k, t in enumerate(texts(svg_of(page(secs, int(a.args[0])).group(2))), 1):
            print(f"{k:>3}  {t}")
    elif a.cmd == "placeholders":
        for i, m in enumerate(secs, 1):
            ph = [t for t in texts(svg_of(m.group(2))) if is_ph(t)]
            if ph:
                print(f"第 {i} 页：" + "；".join(dict.fromkeys(ph)))
    elif a.cmd == "extract":
        pathlib.Path(a.args[1]).write_text(svg_of(page(secs, int(a.args[0])).group(2)))
        print("已导出", a.args[1])
    elif a.cmd == "put":
        m = page(secs, int(a.args[0]))
        new_svg = pathlib.Path(a.args[1]).read_text().strip()
        assert new_svg.startswith("<svg") and new_svg.endswith("</svg>"), "文件须是完整的 <svg>…</svg>"
        b = backup(deck, f"put{a.args[0]}")
        body = m.group(2)
        body = body.replace(svg_of(body), new_svg)
        deck.write_text(s[:m.start(2)] + body + s[m.end(2):])
        print("已替换，备份在", b)
    elif a.cmd == "replace":
        n, old, new = int(a.args[0]), a.args[1], a.args[2]
        m = page(secs, n)
        body = m.group(2)
        sv0 = body.index("<svg"); sv1 = body.index("</svg>")
        hits = []
        for node in re.finditer(r">([^<>]*)<", body[sv0:sv1]):
            base = sv0 + node.start(1)
            for occ in re.finditer(re.escape(old), node.group(1)):
                hits.append((base + occ.start(), base + occ.end(), node.group(1).strip()))
        if not hits:
            sys.exit("第 %d 页的图面里没有找到：%s（讲稿请用 setnote 修改）" % (n, old))
        if len(hits) > 1 and not a.nth:
            lines = "\n".join(f"  --nth {k}：{h[2]}" for k, h in enumerate(hits, 1))
            sys.exit(f"第 {n} 页「{old}」出现 {len(hits)} 处，请用 --nth 指定：\n{lines}")
        h0, h1, _ = hits[(a.nth or 1) - 1]
        body = body[:h0] + new + body[h1:]
        b = backup(deck, f"replace{n}")
        deck.write_text(s[:m.start(2)] + body + s[m.end(2):])
        print("已替换，备份在", b)
    elif a.cmd == "insert":
        after = int(a.args[0])
        new_svg = pathlib.Path(a.args[1]).read_text().strip()
        assert new_svg.startswith("<svg") and new_svg.endswith("</svg>"), "文件须是完整的 <svg>…</svg>"
        for idd in re.findall(r'id="([^"]+)"', new_svg):
            assert f'id="{idd}"' not in s, f"id {idd} 已存在，换一个页前缀"
        sec = f'\n<section class="slide" data-i="99">\n{new_svg}\n<div class="note">{a.note}</div>\n</section>'
        pos = secs[after - 1].end() if after else secs[0].start() - 1
        b = backup(deck, f"insert{after}")
        deck.write_text(s[:pos] + sec + s[pos:])
        print("已插入为第", after + 1, "页，备份在", b)
    elif a.cmd == "remove":
        m = page(secs, int(a.args[0]))
        b = backup(deck, f"remove{a.args[0]}")
        deck.write_text(s[:m.start()].rstrip("\n") + s[m.end():])
        print("已删除，备份在", b)
    elif a.cmd == "note":
        body = page(secs, int(a.args[0])).group(2)
        mm = re.search(r'<div class="note">(.*?)</div>', body, re.S)
        print(mm.group(1) if mm else "（本页没有讲稿）")
    elif a.cmd == "setnote":
        n = int(a.args[0]); m = page(secs, n); body = m.group(2)
        note = f'<div class="note">{a.args[1]}</div>'
        if re.search(r'<div class="note">.*?</div>', body, re.S):
            body = re.sub(r'<div class="note">.*?</div>', lambda _: note, body, flags=re.S)
        else:
            body += "\n" + note
        b = backup(deck, f"note{n}")
        deck.write_text(s[:m.start(2)] + body + s[m.end(2):])
        print("已更新讲稿，备份在", b)
    elif a.cmd == "backup":
        print(backup(deck, a.args[0] if a.args else "manual"))
    elif a.cmd == "lint":
        bad = 0
        for i, m in enumerate(secs, 1):
            body = m.group(2)
            vis = texts(svg_of(body))
            note = re.search(r'<div class="note">(.*?)</div>', body, re.S)
            vis += [re.sub(r"<[^>]+>", "", note.group(1))] if note else []
            for t in vis:
                for w, why in BANNED:
                    if w in t:
                        print(f"第 {i} 页｜{why}｜{t}"); bad += 1
                if re.search(r"[一-鿿]\s*/\s*[一-鿿]", t):
                    print(f"第 {i} 页｜斜杠并列｜{t}"); bad += 1
        left = sum(1 for m in secs for t in texts(svg_of(m.group(2))) if is_ph(t))
        print(f"禁用写法 {bad} 处；剩余占位文字 {left} 处")
    elif a.cmd == "shots":
        out = pathlib.Path(a.out or (deck.parent / "shots"))
        out.mkdir(exist_ok=True)
        nums = [int(x) for x in a.args] or list(range(1, len(secs) + 1))
        tmp = deck.parent / "._shot.html"
        tmp.write_text(s.replace("</style>", ".slide.on{animation:none!important}.nav,.notepanel{display:none!important}</style>", 1))
        for n in nums:
            f = out / f"page-{n:02d}.png"
            subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--disable-gpu",
                            "--window-size=1600,900", "--force-device-scale-factor=1",
                            "--virtual-time-budget=1500", f"--screenshot={f}", f"{tmp.as_uri()}#{n}"],
                           check=True, capture_output=True)
            print(f)
        tmp.unlink()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
