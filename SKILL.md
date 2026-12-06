---
name: word-fighter
description: 把一份英语词表（Word .docx / Markdown .md / TXT / CSV / JSON）一键生成为《单词拳皇》单文件 HTML 游戏：支持单人挑战 AI（三档难度）与双人同屏抢答，含七种题型、整册/主题整体测试和三档在线排行榜。用于课堂复习、寒假讲义配套、单词默写比赛；输出可直接双击打开、投屏、发班级群，无需服务器。当用户提到「单词拳皇」「单词 PK 游戏」「把词表做成拳皇游戏」「双人抢答课件」「单词拳皇排行榜」时使用。
---

# 单词拳皇 Word Fighter

把一份英语词表变成一个「街机对战式」单词抢答游戏：两名学生同屏，谁先答对谁出招，连对攒满能量放必杀。

产物是**一个 HTML 文件**（约 5.7 MB，图片全部内联），双击即开，不依赖网络、服务器或构建工具。

## 前置条件

- Python 3.8+（macOS / Linux 自带；Windows 用 `python` 而不是 `python3`）
- 不需要 `pip install` 任何东西，不需要联网
- 仓库完整：`templates/game.html` 必须存在（约 5.7 MB），缺了就无法生成

## 使用流程

### 第 1 步 · 确认词表

问清楚三件事：文件在哪、是哪个单元、游戏标题叫什么。格式支持 `.docx / .md / .txt / .csv / .json`；**PDF 不支持**，先转成 Word 或 Markdown（见「常见文档处理」）。

**优先由 Agent 清洗词表**：整册书、带例句的讲义不要直接跑脚本或让用户自己上传，先把原文整理成「英文 中文释义」两列（去掉例句、词性尾巴、页码），再进入构建。自动识别只适合格式规整的小词表。

### 第 2 步 · 先试跑一次（约 10 秒）

```bash
python3 scripts/build.py --words examples/wordlist.md --out /tmp/word-fighter-test.html
```

终端出现 `✅ 12 个词条 → …（5.73 MB）` 说明环境和模板都正常。没有这行就先解决环境问题，不要继续。

### 第 3 步 · 用真实词表构建

```bash
python3 scripts/build.py \
  --words "Unit1 词汇.docx" \
  --unit "Unit 1 · 校园生活" \
  --subtitle "高一寒假讲义 · Unit 1" \
  --title "单词拳皇 · Unit 1" \
  --out "单词拳皇_Unit1.html"
```

- 多个文件一起传：`--words A.md B.docx`，自动合并、按英文去重
- 输出文件名带单元名，方便老师区分多份讲义
- 生成位置就是 `--out` 指定处；给用户的最终产物放用户指定的目录

### 第 4 步 · 核对词条数

```bash
python3 scripts/build.py --words "Unit1 词汇.docx" --out 单词拳皇_Unit1.html --dump-json
```

会同时导出 `单词拳皇_Unit1.json`。打开数一下条数，和原词表对得上再交付——**这一步能拦住 90% 的格式问题**。

### 第 4.5 步 · 拓展题型（可选）

模板除英译中 / 中译英外，还支持五种词形题，可在设置页按题型勾选：

| 题型 | 数据字段 | 例子 |
| --- | --- | --- |
| 词性转换 | `wf` | success → succeed（选项为同词族的 successful / succeed / successfully / success） |
只考直接派生；同词性、同词性多答案、动词加 -ly 的假派生（如 tighten → tightly）会被过滤。

| 名词复数 | `pl` | policy → policies |
| 动词过去式 | `past` | trap → trapped |
| 动词过去分词 | `pp` | prove → proven |
| 语法填空 | `cl` | There is a clear ___ between the two plans.（different）→ difference |

这些答案不在词表里，需要 Agent 按词表生成一份 `wordlab.json`：

```json
{
  "difference": {
    "pos": "n",
    "wf": [["adj", "different"], ["v", "differ"]],
    "pl": "differences",
    "cl": [["There is a clear ___ between the two plans.", "difference", "different"]]
  }
}
```

- `pos`：词条本身的词性（`n / v / adj / adv`），**必填**；没有它就只能靠后缀猜，容易出“同词性转换”
- `wf`：同词族，`[词性, 形式]`，词性用 `n / v / adj / adv`；只写直接派生，不要写反义词、同词性兄弟词
- `pl`：复数；不可数名词不要写
- `cl`：`[含 ___ 的句子, 答案, 括号里给的提示词]`，一句一个数组
- **给 AI Agent 的硬性要求**：`pos`、`wf`、`pl`、`cl` 都是你在「生成题库」阶段查词典得出的，**不是让游戏运行时联网查**。每一条先查后写，查不到就不写。
  1. `pos`：用 Datamuse 取首要词性（`https://api.datamuse.com/words?sp=<word>&md=p&max=1`）；多词性时取教材语境下的词性。
  2. `wf`：用 WordNet 查 `derivationally related forms`，只保留**词性不同**的直接派生；同词性兄弟词、反义词、语义跑偏的一律不要。
  3. 每个派生词都要在 ECDICT 里查得到；查不到就是生造词，删掉。
  4. `pl` / `cl` 的答案也要在 ECDICT 里确认词形存在；不可数名词不写 `pl`。
  5. 写完跑 `scripts/audit_wordlab.py`，报错改到 0 再构建。
- **不要为了凑题量编词**：词典查不到、词性对不上、同词性有多个答案（excited / exciting）、`distinguished→distinguishable`、`tighten→tightly`，都不写。

可直接粘给 AI Agent 的一条指令：

> 你是《单词拳皇》词库生成 Agent。逐个词查 Datamuse / WordNet / ECDICT，确认词性和直接派生后再写 `wordlab.json`；同词性、反义词、生造词、语义跑偏的派生一律不写；最后跑 `scripts/audit_wordlab.py`，0 错误才交付。

生成 `wordlab.json` 后，先跑本 Skill 自带的审计脚本：

```bash
# 只做结构、同词性派生、黑名单校验
python3 scripts/audit_wordlab.py --wordlab wordlab.json

# 再用 ECDICT 校验词形是否真实存在（推荐）
# ECDICT 开源地址：https://github.com/skywind3000/ECDICT
python3 scripts/audit_wordlab.py --wordlab wordlab.json --ecdict /path/to/ecdict.csv
```

脚本会检查：`pos` 是否合法、`wf` 是否跨词性、派生词/复数/语法填空答案是否被 ECDICT 收录、是否命中 `distinguished→distinguishable`、`tighten→tightly` 这类语义黑名单。有错误时退出码为 1，修完再构建。也可以直接审 HTML：`--html 单词拳皇_Unit1.html`。

构建时加 `--wordlab wordlab.json`；不加也能正常生成，只是只有中英互译题。

### 第 5 步 · 打开验收

```bash
open 单词拳皇_Unit1.html        # macOS
start 单词拳皇_Unit1.html       # Windows
```

检查四件事：首页「讲义主题」显示的是你设置的单元名；点「开战」能正常出题；点一下题目能朗读英文；页面没有明显裂图。

### 第 6 步 · 交付

把 HTML 文件发给用户，说明「双击用 Chrome / Edge 打开」。不要发模板，也不要发整个仓库。

## 输入格式

| 格式 | 写法 |
| --- | --- |
| `.docx` | 两列表格（一行一词），或每段「英文 中文」 |
| `.md` | 表格 / `-` 列表 / `1.` 列表都行 |
| `.txt` | 每行 `nervous 紧张的`，也支持 `英文\|中文` |
| `.csv` | 两列 `word,meaning`，可带表头 |
| `.json` | `[{"en":"nervous","cn":"紧张的"}]` 或 `{"items":[...]}` |

识别规则：

- 第一列必须是英文，释义列必须含中文，否则该行被跳过
- 表头行（`word` / `单词` / `english` 等）自动跳过
- 英文末尾的词性标记自动剥离：`nervous adj.` → `nervous`，`take up phr.` → `take up`
- 三列表格（单词 / 词性 / 释义）自动跳过中间的词性列，释义照样取到
- 整句、例句默认跳过（句末标点、逗号分号、超过 5 个词、中文释义带句号等），并打印跳过条数；要保留加 `--keep-sentences`
- 英文重复的自动去重，保留第一次出现的释义
- 编码自动识别：UTF-8 优先，失败回退 GB18030（Windows 记事本 / Excel 导出的中文文件可直接用）

## 常见文档处理

| 情况 | 处理 |
| --- | --- |
| 只有 PDF | 用 Word 打开另存为 `.docx`，或 `pdftotext -layout x.pdf x.txt` |
| Word 是扫描件 / 图片 | 先 OCR 成文字，否则解析不到任何词条 |
| 表格三列：单词 / 词性 / 释义 | 直接可用，词性列自动跳过 |
| 整册书 / 含大量例句 | 直接跑，例句自动跳过并报数；确认无误后交付 |
| 一个词多条释义 | 用中文分号连接：`nervous 紧张的；不安的` |
| 词表里有例句、页码 | 不影响，解析不到「英文 + 中文」的行会自动跳过 |

## 参数

| 参数 | 默认 | 作用 |
| --- | --- | --- |
| `--words` | 必填 | 一个或多个词表文件 |
| `--out` | `单词拳皇.html` | 输出路径 |
| `--title` | `单词拳皇` | 浏览器标签标题 |
| `--subtitle` | 双人同屏 · … | 首页标题下的一行说明 |
| `--unit` | `我的词表` | 题库单元名（显示在「讲义主题」下拉框） |
| `--template` | `templates/game.html` | 自定义模板 |
| `--keep-sentences` | 关 | 保留被判定为例句的行（默认自动跳过） |
| `--dump-json` | 关 | 额外导出解析结果，便于核对 |
| `--wordlab` | 空 | 拓展题型数据 JSON（词性转换 / 复数 / 语法填空） |

## 验收清单

- [ ] 终端最后一行是 `✅ N 个词条`，N 与词表条数一致
- [ ] 产物 ≥ 5.5 MB（明显偏小说明模板没读到）
- [ ] 双击能打开，首页「讲义主题」是设定的单元名
- [ ] 点「开战」能出题，题目能朗读
- [ ] 方向选「自动」，多刷几题能看到词性转换 / 复数 / 语法填空（有 wordlab 时）
- [ ] 随便答一题，能看到出招动画与扣血

## 排错

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `没有解析到有效词条` | 第一列不是英文，或第二列没有中文 | 打开文件看两列内容；Word 扫描件需先 OCR |
| `N 个词条` 比预期少很多 | 三列表格把词性当释义；或整段文字没有分行 | 改成两列、一词一行 |
| `不支持的文件类型` | 传了 PDF / xlsx | 先转 docx / md / csv |
| `模板不存在` | 没在仓库根目录执行，或模板缺失 | `cd` 到仓库根目录再跑，确认 `templates/game.html` 在 |
| 生成的页面空白 | 模板被改坏 / 占位符被替换掉 | 重新 `git clone` 一份模板 |
| 中文乱码 | 文件是少见编码 | 另存为 UTF-8 后重试（GB18030 已自动兼容） |

## 课堂上怎么用

- 投屏用 1920×1080 或 1280×720；页面在 ≤820px 高度会自动切紧凑版，保证「开战」按钮在首屏
- 平板竖屏会提示「请横屏使用」，属正常
- 出题朗读走浏览器 TTS，Chrome / Edge 效果最好；Safari 首次需要点一下页面才出声
- 发班级群直接发 HTML 文件；微信内置浏览器可能限制下载，建议用系统浏览器打开

## 安装

```bash
# Claude Code
git clone https://github.com/Kiren-claude/word-fighter-skill.git ~/.claude/skills/word-fighter

# 其他支持 SKILL.md 的 agent：把整个文件夹放进它的 skills 目录，重启即可
```

## 目录结构

```
.
├── SKILL.md                  # 本文件
├── README.md
├── LICENSE
├── scripts/build.py          # 词表 → HTML（仅标准库）
├── templates/game.html       # 游戏模板（占位符 __WORD_FIGHTER_UNITS__ 等）
├── examples/
│   ├── wordlist.md           # 12 词，最小示例
│   ├── wordlist.docx         # 同样的 12 词，Word 表格
│   ├── wordlist.json
│   └── demo-words.md         # 44 词，线上试玩同款
├── docs/index.html           # GitHub Pages 在线试玩（构建产物）
└── assets/screenshot.jpg
```

## 注意

- 模板里的英雄立绘与动作帧为 AI 生成素材，随仓库以 MIT 协议提供；商业发行请自行确认素材合规性
- 单文件已内联全部图片，约 5.7 MB；要更小只能压缩模板里的 WebP data URL
- 生成的文件纯本地运行，不含任何统计上报
