# Help-Me-Turn-Pro-Skill

turn pro，转为职业选手，也就是转正。skill 名为 `turn-pro`。

一个 Claude Code skill，用于制作试用期转正述职的 HTML 幻灯片。Claude 通过多轮追问向汇报人挖出试用期的事实、数据和素材，再把 16 页模板里的占位逐页替换成真实内容，并在每次修改后截图自查。

## 适用场景

- 准备转正答辩，手里有做过的事，但缺少数字和讲述结构；
- 已有一份半成品述职材料，需要补全数据、统一口径、提升图面表达；
- 用模拟用户做述职材料的追问与制作实验。

## 包含内容

| 路径 | 内容 |
|---|---|
| `SKILL.md` | 工作定义、铁律、分阶段流程、追问与填充方法摘要 |
| `references/deck-anatomy.md` | 16 页逐页结构、占位、所需材料；按痛点形态与行动形态选模板 |
| `references/interview-playbook.md` | 追问原则、分阶段问题库、挖数字与挖故事的方法、弱回答的追问话术 |
| `references/visual-craft.md` | 美观要素、设计规范（颜色、网格、字号、圆角）、组件与创新边界 |
| `references/editing-deck.md` | deckkit 与 svgkit 用法、改文字、按数值重画图形、加页、截图自查 |
| `scripts/deckkit.py` | deck 维护工具：列页、查占位、替换文字、导出与写回 SVG、插页、截图、lint |
| `scripts/svgkit.py` | SVG 组件库：页眉、STAR 进度块、页脚、任务目标栏、箭头、弧线箭头 |
| `template/deck.html` | 16 页单文件 HTML 模板，内容均为占位 |

## 模板结构

| 放映页 | 内容 |
|---|---|
| 1 | 封面 |
| 2 | 个人介绍 |
| 3 | 工作背景 STAR 总览与三个项目索引 |
| 4 至 7 | 主项目：痛点数字墙、方案全景、关键行动、成果对比 |
| 8、9 | 项目 02：需求耗时时间轴、流程前后对比 |
| 10、11 | 项目 03：供需缺口、截图标注 |
| 12 | 自我评估：能力雷达、优势、不足与改进 |
| 13 至 15 | 下一阶段路线图、阶段演进、年度目标与所需支持 |
| 16 | 结束页 |

放映时方向键翻页，F 全屏，N 打开讲稿；打印时每页一张。

## 安装

```bash
git clone https://github.com/gaowanqi08141999/Help-Me-Turn-Pro-Skill.git ~/.claude/skills/turn-pro
```

```bash
mkdir -p ~/dev/zhuanzheng-deck/archive && cp ~/.claude/skills/turn-pro/template/deck.html ~/dev/zhuanzheng-deck/
```

安装后在 Claude Code 里说「帮我做转正述职」「问我问题把述职材料补全」即可触发。deck 默认路径为 `~/dev/zhuanzheng-deck/deck.html`，其他位置可在 deckkit 命令中用 `--deck` 指定。

## 运行要求

- Python 3.9 及以上，仅用标准库；
- 截图功能需要本机安装 Google Chrome（macOS 默认路径）；其他系统须修改 `scripts/deckkit.py` 中的 Chrome 路径。

## 说明

- 模板未内嵌任何商用字体，西文字体回落到系统字体；持有字体授权的使用者可自行以 base64 内嵌；
- 配色为通用的青色系品牌规范，可按自己团队的视觉规范替换 `references/visual-craft.md` 第三节与模板中的色值；
- skill 内记录的「用户确认过与否定过的设计」来自制作模板时的真实反馈，可作为同类材料的参考。
