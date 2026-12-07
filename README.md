# 单词拳皇 · Word Fighter

把词表变成街机对战：两名学生同屏抢答，先答对者出招，连对攒满能量放必杀。

**一份词表 → 一个 HTML 文件**，双击即开，不用服务器、不用联网、不用装任何东西。

▶ **[在线试玩](https://kiren-claude.github.io/word-fighter-skill/)**（译林 7 册整合版）

![首页](assets/screenshot.jpg)

## 玩法

- 答对一题，角色出招，对敌方造成 15 点伤害。
- 答错一题，被对手反击，自己掉 8 点血。
- 答对能量 +1 格，答错 -1 格；满 3 格可放必杀。
- 必杀造成 30 点伤害，释放后能量清零，并跳过当前题、揭示正确答案。
- 抢答模式：双方同时作答，先答对先出招；回合模式：双方轮流作答。
- HP 可选 60 / 100 / 160 / 220；普通题 10 秒，语法填空 15 秒。
- 10 个英雄，每个有独立必杀演出：烈风百裂拳、幻狐影袭、陨石重踏、影分身斩、超载粒子炮、猛虎下山、龙鳞爆裂、狮王咆哮、绝对零度、凤凰天翔。

## 快速开始

```bash
git clone https://github.com/Kiren-claude/word-fighter-skill.git
cd word-fighter-skill

# 先跑一遍示例，确认环境正常
python3 scripts/build.py \
  --data data/units_yilin.json \
  --wordlab data/wordlab_yilin.json \
  --out 单词拳皇.html
open 单词拳皇.html          # Windows 双击即可
```

换成自己的词表（JSON）：

```bash
python3 scripts/build.py --data 我的词汇表.json \
  --wordlab 我的词形数据.json \
  --title "单词拳皇 · 高二" \
  --hub "./译林版整合.html" \
  --out 单词拳皇_高二.html
```

`--hub` 控制顶部「🏠 基地」的跳转地址；不放整合页时省略，默认跳到线上基地。

## 词表格式

支持「册 → 单元 → 词条」结构，也支持扁平数组：

```json
{
  "themes": [{
    "name": "必修一",
    "lessons": [{
      "name": "Unit 1 Back to school",
      "words": [
        {"en": "potential", "cn": "潜力；潜在的", "pos": "n",
         "infl": [{"type": "副词", "word": "potentially"}],
         "cl": [["She has great ___ in music.", "potential", "potential"]]}
      ]
    }]
  }]
}
```

`infl` 支持 `名词/动词/形容词/副词/复数/过去式/过去分词`，也可以写 `n/v/adj/adv/pl/past/pp`。扁平数组会自动放进「我的词表 / Unit 1」。

## 功能

- 单人闯关：学生 VS AI，三档难度。
- 双人同屏：左右答题板，先答对先出招。
- 战斗菜单：计时器下方「☰ 菜单」可暂停，提供「继续游戏 / 重新开始 / 返回首页」；暂停时计时和 AI 都会停下。
- 七种题型：英译中、中译英、词性转换、复数、过去式、过去分词、语法填空；未连接 AI 时只出英译中 / 中译英，其余五类必须由 AI 出题。
- 关卡编排：每册按 Unit 1–4、整册汇总连续编号，7 册共 35 关；选关卡显示「第 N 关」。
- 三档在线排行榜：主字显示教材关卡，小字显示教材单元，副行显示本局答题数；断网退化为本机榜。
- 排行榜管理：右上角「管理」输入管理员口令后，可删除在线用户。
- **AI 出题**：右下角「⚡ AI 出题」，支持硅基流动、智谱、百度千帆、本地模拟或自定义 OpenAI 兼容接口；API Key 只存本机浏览器。
- **基地入口**：顶部「🏠 基地」由 `--hub` 控制。

## 目录

```
word-fighter-skill/
├── SKILL.md
├── scripts/build.py
├── assets/word-king.template.html
├── references/example-words.json
├── data/units_yilin.json
├── data/wordlab_yilin.json
└── dist/
```

`templates/game.html` 是旧版构建器遗留文件，不再被当前 `scripts/build.py` 使用。

## 验收

```bash
python3 scripts/build.py \
  --data data/units_yilin.json \
  --wordlab data/wordlab_yilin.json \
  --out /tmp/单词拳皇_示例.html
```

打开 HTML 后检查：首页两个模式、选关页 35 关、答对出招、答错掉血、满能量必杀、菜单暂停、顶部基地、右下角 AI 出题弹窗。

## 排错

| 现象 | 处理 |
| --- | --- |
| `template does not contain const WORDLAB` | 使用默认 `assets/word-king.template.html` |
| `no valid words after cleaning` | 检查 `en` 以字母开头、`cn` 非空 |
| 某单元没有词形题 | 补 `infl` 的复数 / 过去式 / 过去分词 |
| 基地按钮 404 | 线上用默认地址；本地传 `./译林版整合.html` |
| 旧 `--words` 命令报错 | 当前构建器用 `--data` + `--wordlab`，词表先转成 JSON |
