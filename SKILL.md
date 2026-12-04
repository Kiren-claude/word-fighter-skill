---
name: word-fighter
description: 把一份英语词表（Word .docx / Markdown .md / TXT / CSV / JSON）一键生成为《单词拳皇》双人同屏抢答 PK 的单文件 HTML 游戏。用于课堂复习、寒假讲义配套、单词默写比赛；输出可直接双击打开、投屏、发班级群，无需服务器与联网。当用户提到「单词拳皇」「单词 PK 游戏」「把词表做成拳皇游戏」「双人抢答课件」时使用。
---

# 单词拳皇 Word Fighter

把一个词表变成一局「街机对战式」的单词抢答游戏：两名学生同屏，谁先答对谁出招，连对攒满能量放必杀。

产物是**一个 HTML 文件**（约 5.7 MB，图片全部内联），双击即开，不依赖网络、服务器或任何构建工具。

## 什么时候用

- 老师想把本单元 / 本讲义的词表做成课堂比赛
- 需要双人同屏 PK、投屏演示、寒假作业配套小游戏
- 手上只有一份 Word 或 Markdown 词表，不想手动录题

## 输入

| 格式 | 说明 |
| --- | --- |
| `.docx` | Word 表格或「英文 中文」段落均可；表格一行一个词 |
| `.md` | 支持 Markdown 表格、`-` 无序列表、`1.` 有序列表 |
| `.txt` | 每行 `英文 中文释义`，也支持 `英文|中文` |
| `.csv` | 两列：`word,meaning`（可带表头） |
| `.json` | `[{"en":"nervous","cn":"紧张的"}]` 或 `{"items":[...]}` |

识别规则：第一个字段必须是英文，第二个字段必须含中文；表头行（word / 单词 / english）会自动跳过；重复词条按英文去重。

## 用法

```bash
# 最简：一份词表 → 一个游戏
python3 scripts/build.py --words 词汇表.docx --out 单词拳皇.html

# 完整参数
python3 scripts/build.py \
  --words Unit1.md Unit2.docx \
  --title "单词拳皇 · 高一寒假" \
  --subtitle "高一寒假讲义 · Unit 1–2" \
  --unit "Unit 1–2 合辑" \
  --out 单词拳皇_Unit1-2.html
```

| 参数 | 默认 | 作用 |
| --- | --- | --- |
| `--words` | 必填 | 一个或多个词表文件，自动合并去重 |
| `--out` | `单词拳皇.html` | 输出路径 |
| `--title` | `单词拳皇` | 浏览器标签标题 |
| `--subtitle` | 双人同屏 · … | 首页标题下的一行说明 |
| `--unit` | `我的词表` | 题库单元名（显示在「讲义主题」下拉框） |
| `--template` | `templates/game.html` | 自定义模板 |
| `--dump-json` | 关 | 同时导出解析后的词表 JSON，便于核对 |

脚本只依赖 Python 3 标准库，不需要 pip 安装任何东西。

## 输出

单个 `.html`，内置：

- 10 位英雄、每人 3 个普攻 + 1 个必杀（40 张逐招式动作帧，WebP 内联）
- 抢答 / 回合两种模式，英译中 / 中译英 / 自动三种方向，60–220 四档血量
- 出题自动朗读英文（浏览器 TTS，可在设置里关掉）
- 必杀技全屏特写、粒子与顿帧演出
- 题库后台：粘贴批量录题，或直接上传 Word / Markdown / CSV / JSON
- 自定义题库存在浏览器 localStorage，下次打开还在

## 使用建议

- 课堂上用 1920×1080 或 1280×720 投屏；页面在 ≤820px 高度会自动切紧凑版，保证「开战」按钮在首屏
- 平板竖屏会提示「请横屏使用」，属正常
- TTS 走浏览器语音，Chrome / Edge 效果最好；Safari 首次需用户点一下页面才能出声
- 发到班级群时直接发 HTML 文件；微信内置浏览器可能限制下载，建议用浏览器打开

## 目录结构

```
.
├── SKILL.md
├── README.md
├── LICENSE
├── scripts/build.py          # 词表 → HTML
├── templates/game.html       # 游戏模板（占位符：__WORD_FIGHTER_UNITS__ 等）
├── examples/
│   ├── wordlist.md
│   ├── wordlist.docx
│   └── wordlist.json
└── assets/screenshot.png
```

## 注意

- 模板里的英雄立绘与动作帧为 AI 生成素材，随仓库以 MIT 协议提供；若用于商业发行请自行确认素材合规性
- 单文件已内联全部图片，体积约 5.7 MB；如需更小，可自行压缩 `templates/game.html` 中的 WebP data URL
- 生成的文件不含任何统计上报，纯本地运行
