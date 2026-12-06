# 单词拳皇 · Word Fighter

把词表变成街机对战：两名学生同屏抢答，先答对者出招，连对攒满能量放必杀。

**一份词表 → 一个 HTML 文件**，双击即开，不用服务器、不用联网、不用装任何东西。

▶ **[在线试玩](https://kiren-claude.github.io/word-fighter-skill/)**（译林 7 册整合版）

![首页](assets/screenshot.jpg)

## 快速开始

```bash
git clone https://github.com/Kiren-claude/word-fighter-skill.git
cd word-fighter-skill

# 先跑一遍示例，确认环境正常（应输出 ✅ 12 个词条）
python3 scripts/build.py --words examples/wordlist.md --out 单词拳皇.html
open 单词拳皇.html          # Windows 双击即可
```

生成后**双击打开**，选模式与角色，点「开战」。

换成自己的词表：

```bash
python3 scripts/build.py --words 我的词汇表.docx --unit "Unit 3 词汇" \
  --title "单词拳皇 · 高二" --out 单词拳皇_Unit3.html
```

## 导入词表：推荐用 Agent

`build.py` 的自动解析能处理规整的两列表格，但**整册书或带例句的讲义**不建议直接丢进去——例句、词性注释容易混进词表。

推荐流程：把原始文件交给 AI Agent，让它先整理成「英文 中文释义」的纯词表，再跑 `build.py`。可以直接说：

> 帮我把这份词表整理成单词拳皇的格式：每行「英文 中文释义」，去掉例句和词性尾巴

游戏内题库后台也保留了上传 / 粘贴入口，适合小批量补题。

## 支持的词表格式

| 格式 | 写法 |
| --- | --- |
| Word `.docx` | 两列表格，或每段「英文 中文」 |
| Markdown `.md` | 表格 / `-` 列表 / `1.` 列表 |
| 文本 `.txt` | 每行 `nervous 紧张的` |
| CSV `.csv` | `word,meaning`，可带表头 |
| JSON `.json` | `[{"en":"nervous","cn":"紧张的"}]` |

第一个字段必须是英文，第二个字段含中文即可；表头自动跳过，英文重复自动去重。

## 作为 Agent Skill 安装

```bash
# Claude Code
git clone https://github.com/Kiren-claude/word-fighter-skill.git ~/.claude/skills/word-fighter

# 其他支持 SKILL.md 的 agent：整个文件夹放进它的 skills 目录，重启生效
```

装好后对它说「把这份词表做成单词拳皇」并给出文件路径即可，操作细节见 [SKILL.md](SKILL.md)。

## 特性

- **10 位英雄 / 40 套招式**：每个技能都有独立动作帧，必杀带全屏特写与粒子演出
- **双人同屏**：抢答（谁快谁出招）与回合（轮流答）两种模式
- **四种题型**：英译中、中译英、词性转换（difference → different）、名词复数（policy → policies）、语法填空；后三种只在「自动」方向下混入
- 词性转换只考直接派生：同词性、同词性多答案、动词加 -ly 的假派生会自动过滤
- **拓展题数据可选**：构建时加 `--wordlab wordlab.json`，由 AI Agent 先查 Datamuse / WordNet / ECDICT 确认词性与派生，再写进题库；游戏运行时零词典请求
- **出题朗读**：浏览器 TTS 自动读英文单词，可一键关闭
- **题库后台**：粘贴批量录题，或上传 Word / Markdown / CSV / JSON；自定义单元存在本机
- **投屏友好**：≤820px 高度自动切紧凑版，1280×720 也能完整显示「开战」

## 目录

```
SKILL.md              Agent 使用说明（工作流 / 验收 / 排错）
scripts/build.py      词表 → 单文件 HTML（仅标准库）
templates/game.html   游戏模板，含占位符
examples/             md / docx / json 三种格式示例词表
docs/index.html       在线试玩页（构建产物）
```

## 常见问题

**词表里有 PDF？** 先另存为 `.docx`，或用 `pdftotext -layout a.pdf a.txt` 转文本，再构建。

**导入条数比预期少？** 多半是 Word 里用了三列表格（单词 / 词性 / 释义），脚本只取前两列。把词性并进释义或删掉该列。

**中文乱码？** 文本文件另存为 UTF-8；GB18030 已自动兼容。

**生成的文件多大？** 约 5.7 MB，全部图片内联，方便单文件转发。

**能改成自己的题库吗？** 能。生成后的 HTML 里点「题库后台」，可直接粘贴录入，或上传 Word / Markdown / CSV / JSON；自定义单元存在浏览器本地。

## 自定义

- 改默认血量 / 模式：编辑 `templates/game.html` 里的 `const cfg`
- 改配色：搜索 `--gold` `--purple` 等 CSS 变量
- 加英雄：在 `HEROES`、`ARTS`、`FIGFRAMES` 中按现有结构追加

## License

MIT
