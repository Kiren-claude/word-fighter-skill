---
name: word-king
display_name: 单词拳皇
description: 把英语词表或整册教材词库生成为《单词拳皇》单文件 HTML 双人答题格斗游戏：支持英译中、中译英、名词复数、动词过去式、动词过去分词、词性转换、语法填空，内置单人 AI 闯关、双人同屏 PK、三档在线排行榜和可选的 AI 出题。用于课堂复习、单元/整册测试、寒假讲义配套和单词比赛；输出双击即可打开，无需服务器。当用户提到「单词拳皇」「词汇拳皇」「单词格斗」「双人 PK 背单词」「把词表做成拳皇」时使用。
---

# 单词拳皇

把词表变成「答对出招、答错挨打」的拳皇风格单词对战。产物是一个 HTML 文件，CSS、JS、角色立绘、音效、词库全部内联；在线排行榜是唯一联网增强，断网自动退化成本机榜。

## 快速开始

```bash
python3 scripts/build.py \
  --data references/example-words.json \
  --out "单词拳皇.html"
```

替换成自己的词表：

```bash
python3 scripts/build.py \
  --data /path/to/words.json \
  --title "单词拳皇 · 高一寒假" \
  --hub "./译林版整合.html" \
  --out "/path/to/单词拳皇_高一寒假.html"
```

- `--hub` 控制顶部「🏠 基地」跳转；放进本地 `ai` 文件夹时传 `./译林版整合.html`。
- 不要读取 `assets/word-king.template.html` 全文；它约 7MB，直接作为模板使用。

## 输入数据

支持主题/单元结构或扁平词表：

```json
{
  "themes": [{
    "name": "必修一",
    "lessons": [{
      "name": "Unit 1 Back to school",
      "words": [{
        "en": "potential",
        "cn": "潜力；潜在的",
        "pos": "n",
        "infl": [
          {"type": "副词", "word": "potentially"},
          {"type": "复数", "word": "potentials"}
        ],
        "cl": [["She has great ___ in music.", "potential", "potential"]]
      }]
    }]
  }]
}
```

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `themes[].name` | 是 | 册名 |
| `lessons[].name` | 是 | 单元名 |
| `words[].en` | 是 | 英文词条 |
| `words[].cn` | 是 | 中文释义 |
| `words[].pos` | 否 | `n` / `v` / `adj` / `adv` |
| `words[].infl` | 否 | 词形，`type` 用中文或 `n/v/adj/adv/pl/past/pp` |
| `words[].cl` | 否 | 语法填空 `[句子, 答案, 提示词]` |

扁平词表会自动放进「我的词表 / Unit 1」。

## 功能

- 单人闯关：学生 VS AI，三档难度。
- 双人同屏：左右答题板，先答对先出招。
- 七种题型：英译中、中译英、词性转换、复数、过去式、过去分词、语法填空。
- 三档在线排行榜，断网退化为本机榜。
- AI 出题：右下角「⚡ AI 出题」，支持硅基流动、智谱、百度千帆、本地模拟或自定义 OpenAI 兼容接口；API Key 只存本机浏览器。
- 基地入口：顶部「🏠 基地」由 `--hub` 控制。

## 验收

- 构建输出 `built ... themes=N units=N words=N`
- 首页能进入「单人闯关」「双人同屏」
- 选关页能看到所有册和单元
- 开战后四个选项不重复；答对出招、答错掉血
- 顶部「🏠 基地」可跳转
- 右下角「⚡ AI 出题」能打开设置弹窗

## 目录

```
word-king/
├── SKILL.md
├── scripts/build.py
├── assets/word-king.template.html
├── references/example-words.json
└── data/
```

## 排错

| 现象 | 处理 |
| --- | --- |
| `template does not contain const WORDLAB` | 使用默认 `assets/word-king.template.html` |
| `no valid words after cleaning` | 检查 `en` 以字母开头、`cn` 非空 |
| 某单元没有词形题 | 补 `infl` 的复数/过去式/过去分词 |
| 基地按钮 404 | 线上用默认地址；本地传 `./译林版整合.html` |
