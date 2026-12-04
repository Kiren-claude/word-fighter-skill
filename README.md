# 单词拳皇 · Word Fighter

把词表变成街机对战：两名学生同屏抢答，先答对者出招，连对攒满能量放必杀。

**一份词表 → 一个 HTML 文件**，双击即开，不用服务器、不用联网、不用装任何东西。

▶ **[在线试玩](https://kiren-claude.github.io/word-fighter-skill/)**（44 词示例）

![首页](assets/screenshot.jpg)

## 快速开始

```bash
git clone <this-repo>
cd word-fighter-skill

python3 scripts/build.py --words examples/wordlist.md --out 单词拳皇.html
open 单词拳皇.html          # Windows 直接双击
```

换成自己的词表：

```bash
python3 scripts/build.py --words 我的词汇表.docx --unit "Unit 3 词汇" \
  --title "单词拳皇 · 高二" --out 单词拳皇_Unit3.html
```

## 支持的词表格式

| 格式 | 写法 |
| --- | --- |
| Word `.docx` | 两列表格，或每段「英文 中文」 |
| Markdown `.md` | 表格 / `-` 列表 / `1.` 列表 |
| 文本 `.txt` | 每行 `nervous 紧张的` |
| CSV `.csv` | `word,meaning`，可带表头 |
| JSON `.json` | `[{"en":"nervous","cn":"紧张的"}]` |

第一个字段必须是英文，第二个字段含中文即可；表头自动跳过，英文重复自动去重。

## 特性

- **10 位英雄 / 40 套招式**：每个技能都有独立动作帧，必杀带全屏特写与粒子演出
- **双人同屏**：抢答（谁快谁出招）与回合（轮流答）两种模式
- **三种方向**：英译中、中译英、自动混合
- **出题朗读**：浏览器 TTS 自动读英文单词，可一键关闭
- **题库后台**：粘贴批量录题，或上传 Word / Markdown / CSV / JSON；自定义单元存在本机
- **投屏友好**：≤820px 高度自动切紧凑版，1280×720 也能完整显示「开战」

## 目录

```
scripts/build.py      词表 → 单文件 HTML（仅标准库）
templates/game.html   游戏模板，含占位符
examples/             三种格式的示例词表
```

## 自定义

- 改默认血量 / 模式：编辑 `templates/game.html` 里的 `const cfg`
- 改配色：搜索 `--gold` `--purple` 等 CSS 变量
- 加英雄：在 `HEROES`、`ARTS`、`FIGFRAMES` 中按现有结构追加

## License

MIT
