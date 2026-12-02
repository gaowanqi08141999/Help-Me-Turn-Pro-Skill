# 修改 deck.html 的方法

## 一、文件结构

```
~/dev/zhuanzheng-deck/
  deck.html        唯一正本（首次由 template/deck.html 复制而来）
  materials.md     材料台账（由你创建和维护）
  archive/         历次备份与早期单页文件，只读
  shots/           deckkit shots 的截图输出
```

`deck.html` 的组成：

- `<style>`：放映布局、动效、讲稿面板、打印样式；
- 每页一个 `<section class="slide" data-i="…">`，内含一个 `<svg viewBox="0 0 1600 900">` 和一个 `<div class="note">`（讲稿，放映时按 N 显示）；
- 末尾的翻页按钮与脚本：页面顺序按 `section` 在文件中的先后，`data-i` 不参与逻辑；`#n` 打开第 n 页；`go(n)` 跳到第 n+1 页（0 起算）。

页面内文字都是 SVG 的 `<text>` 与 `<tspan>`，坐标是画布坐标。第 1、2、16 页的呼吸光晕依赖 `.h0`、`.h1` 两个类的 `transform-origin`，挪动这些圆时一并修改。

## 二、deckkit.py 常用操作

脚本位置：`~/.claude/skills/turn-pro/scripts/deckkit.py`，默认操作正本，`--deck` 可指定其他文件。页码按放映顺序 1 起算。

```bash
python3 deckkit.py list                 # 每页的页签、标题、剩余占位数
python3 deckkit.py placeholders         # 每页还剩哪些占位文字
python3 deckkit.py texts 4              # 第 4 页全部文字，带序号
python3 deckkit.py replace 4 "XX" "12" --nth 1   # 只改第 4 页里第 1 处 XX
python3 deckkit.py tw "对公司全球产品线了解不足" 18  # 估算文字宽度
python3 deckkit.py extract 10 p10.svg   # 导出第 10 页 SVG
python3 deckkit.py put 10 p10.svg       # 写回第 10 页（自动备份）
python3 deckkit.py insert 9 new.svg --note "<b>本页回答</b>：……"   # 插到第 9 页之后
python3 deckkit.py remove 12            # 删除第 12 页（须先征得用户同意）
python3 deckkit.py setnote 4 "<b>本页回答</b>：……；<br><b>讲法</b>：……"
python3 deckkit.py lint                 # 禁用写法与剩余占位
python3 deckkit.py shots 4 5            # 截图到 shots/page-04.png 等
```

写操作（replace、put、insert、remove、setnote）都会先把正本备份到 `archive/`。

## 三、改文字

1. 先不带 `--nth` 跑一次 `replace`：只有一处就直接替换；有多处时会列出每一处所在的整行文字和对应的 `--nth` 序号，按列表选。同一行里有两个 XX 时会列成两处。`replace` 只改图面，不碰讲稿，讲稿用 `setnote`；
2. 一个 `<text>` 里有多个 `<tspan>` 时（例如标题加副标题、任务目标句），`replace` 只改匹配到的那一段文字，其余样式保留；
3. 改完立刻 `shots N` 看图。新文字更长时按顺序处理：精简措辞 → 拆成两行（新增一个 `<text>`，行距约为字号的 1.4 倍）→ 缩小字号（说明文字不小于 17，标题不小于 26）；
4. 数字连同单位一起检查：大数字后面的单位在 `<tspan>` 里，单位变了（h 改成天）要一起改。

## 四、改图形

真实数据进来后，以下图形必须按数值重算，不能只改标签。做法都是 `extract` → 用 Python 或手工改坐标 → `put` → `shots`。

| 页面 | 元素 | 计算方法 |
|---|---|---|
| 第 4 页 | 占比条 | 红色条宽度 = 496 × 占比，起点 x = 152 |
| 第 6 页 | 使用人数曲线 | 基线 y = 770；设最大人数对应 y = 540，点的 y = 770 − 230 × 人数 ÷ 最大人数；四个点 x 为 278、626、974、1322；曲线用平滑三次贝塞尔经过各点，面积填充闭合到基线 |
| 第 7 页 | 前后对比条 | 每组取两值中较大者为满长 520，另一条按比例；起点 x = 220 |
| 第 8 页 | 分段横条 | 每段占位宽 = 1360 × 该环节天数 ÷ 总天数（取整），矩形实际宽度 = 占位宽 − 6，下一段 x = 上一段 x + 占位宽 |
| 第 10 页 | 月度柱 | 基线 y = 560；每单位高度 k = 220 ÷ 最大月需求量（最高柱约 220，上方留给「缺口」标注）；灰色部分高 = min(需求, 产能) × k，自基线向上；红色部分高 = (需求 − 产能) × k，底边在产能线上方 2；产能线 y = 560 − 产能 × k；「缺口」标注 y = 最高柱顶 − 14 |
| 第 12 页 | 雷达 | 中心 (400, 500)，半径 180，底网五圈对应 1 至 5 分；第 i 个轴角度 = −90° + 60° × i（i 从 0 起，顺时针：设计、工程、运营、业务洞察、团队协作、项目管理）；点坐标 = 中心 + 180 × 分值 ÷ 5 × (cos, sin)；当前与期望两个多边形和六个圆点都要改 |
| 第 13 页 | 路线图条 | 起点 x = 340 + 起始季度序号 × 285 + 8，宽 = 跨越季度数 × 285 − 16 |
| 第 9 页 | 流程步骤块 | 步骤数变化时重新均分；改进后一行保持明显更短，空出的宽度给「节省」虚线框 |

雷达图、柱状图这类可以直接复用构建时的计算方式：在 Python 里算好坐标，生成新的 `<polygon points>` 或 `<rect>` 字符串，替换导出的 SVG 中对应元素。

## 五、换模板与加页

1. 用 svgkit 生成新页：

```python
import sys
sys.path.insert(0, __import__("os").path.expanduser("~/.claude/skills/turn-pro/scripts"))
from svgkit import *

p = "p20"                       # 新的唯一前缀
s = head(p, "07 项目 02", "项目名称", "一句话写明核心痛点", cur="ST")
s += ...                        # 主体，坐标遵守 visual-craft.md 的网格
s += tband(p, 636, [("将 ", T1), ("XX", BRI)], ["时限 X 周"])
s += foot("07")
open("new.svg", "w").write(svg(s))
```

2. `deckkit.py insert 7 new.svg --note "…"` 插到目标位置，确认无误后经用户同意 `remove` 旧页；
3. 页数变化后，同步修改：各页页签与页脚的编号、第 3 页索引卡的页码、讲稿中的页码引用、STAR 进度块的状态；
4. 想复用现有某页的版式时，`extract` 导出后把 id 前缀整体替换成新前缀再改内容。

## 六、插入截图

```python
import base64
b64 = base64.b64encode(open("shot.png", "rb").read()).decode()
img = f'<image x="136" y="290" width="848" height="480" preserveAspectRatio="xMidYMid slice" href="data:image/png;base64,{b64}"/>'
```

放进截图标注页的浏览器框内容区（替换掉灰色线框占位），然后把编号标注点移到对应功能上。截图先压缩到宽 1600 以内、单张不超过 800 KB。用户提供的截图在 `~/Downloads` 等受保护目录时，请用户把文件放到家目录下的普通文件夹。

## 七、自查

每次改完：

1. `deckkit.py shots N` 生成截图，用 Read 工具打开 PNG 亲自看；
2. 检查：文字是否超出卡片、是否与其他元素重叠、数字和单位是否对齐、图形比例是否与数值一致、颜色语义是否正确；
3. 一个阶段结束时跑 `deckkit.py lint`，并全量 `shots` 逐页过一遍；
4. 把截图发给用户确认：当前环境有发文件的工具（例如 SendUserFile）就直接发图；没有就告诉用户截图路径，或请用户打开 deck 翻到对应页。用户确认后再进入下一阶段。

`shots` 截图时会临时关闭翻页淡入动效并隐藏翻页按钮与讲稿面板，截图即为页面本身的样子。
