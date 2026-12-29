<div align="center">

# STEM Exam Sprint Skill (`stem-exam-sprint`)

**大学理工科“零基础 → 高分冲刺”全流程 AI Agent 技能包**

*从多源资料盘点、校园在线测试无损解析、护眼 LaTeX 讲义/题解自动编译质检，到互动陪跑拍照批改、跨会话错因追踪与考前闭卷押题模拟——一套 Skill 打通所有理工科期末周。*

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776AB.svg)](https://www.python.org/)
[![Agent Skill](https://img.shields.io/badge/Standard-Agent%20Skill-8E74BC.svg)](./skills/stem-exam-sprint/SKILL.md)
[![Cross-Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-2E8B57.svg)](#4-快速安装与使用支持主流-ai-agent)

**简体中文** | [English](./README_EN.md)

</div>

---

## 1. 实测产出效果一览（Real Output Showcase）

以下均为本工作流在《材料力学》零基础 5 天期末冲刺中的真实 LaTeX PDF 产出截图（双轮 `XeLaTeX` 自动审计 `Overfull=0 / MissingChar=0 / Undefined=0`）：

|                            在线测试全解析（三档考频 + 整卡不拆页）                            |                              难点保姆级图解秘籍（TikZ 矢量拆解）                              |                           考前专属冲刺笔记（压轴大题 1:1 模板）                            |
| :-------------------------------------------------------------------------: | :----------------------------------------------------------------------------: | :------------------------------------------------------------------------: |
| <img src="./assets/demo_online_test_card.png" width="290" alt="在线测试全解析卡片"/> | <img src="./assets/demo_cheatsheet_visual.png" width="290" alt="难点专题保姆级图解秘籍"/> | <img src="./assets/demo_sprint_note.png" width="290" alt="考前专属冲刺笔记与大题模板"/> |

---

## 2. 核心设计理念：轻脚本 + 软参考，绝不锁死学科

不同理工科差异巨大（力学偏受力图与弯矩图、电工偏电路图、高数偏长推导、化学偏方程式），因此本 Skill 采用 **“通用底层苦力脚本化 + 学科排版教学软参考化”** 架构：

- **通用苦力交给内置零依赖脚本**：`XeLaTeX` 双轮编译审计、PDF 全页网格视觉质检图拼接、高校 MEOL 在线测试 `UTF-8/GB18030` 混编解析与 `base64/.jsp` 原图抢救，全部一键命令搞定。
- **学科表达保持 100% 灵活**：只提供护眼色板、作者徽章、整卡不拆页卡片片段与宏包建议，Agent 可按《材料力学》《理论力学》《机械原理》《电工电子》《高等数学》《线性代数》等任意课程自由适配。
- **全流程总控 + 任意单模块空降**：既可以从 0 启动带完整门课，也可以随时单点调用某一个模块（例如“只帮我抓在线测试”“直接带我学第 4 章”“我这章看不懂，出份图解秘籍”）。

---

## 3. 六大模块与五大实战优化

### 六大模块化工作流

1. **模块 1 · 考前摸底建档与资料盘点**：5 问摸清天数/闭卷范围/目标分，扫描课件、教材、习题册与官方样题，锚定高分值核心考点。
2. **模块 2 · 多源资料与校园平台抓取**：支持本地资料直读 + 高校 MEOL 在线测试无乱码解析（默认屏蔽个人历史作答与得分，保留纯净原题、原图、标答与考频）+ 三级容错降级。
3. **模块 3 · 护眼 LaTeX PDF 资料库生产**：产出冲刺讲义、习题册全解析、在线测试全解析，支持红/黄/青三档考频标注与原题暗坑排查。
4. **模块 4 · A 模式互动陪跑与手写拍照逐行批改**：讲 1 个核心套路 → 出 1–2 道真题母题 → 学生手写拍照 → 逐行精准批改定位真实错因 → 过关进下一章。
5. **模块 5 · 考前专属冲刺笔记与大题模板**：聚合全程亲手暴露的易错点 + 必考压轴大题 1:1 得分模板，生成 6–10 页考前急救手册。
6. **模块 6 · 考前闭卷押题仿真模拟与估分（可选）**：严格对标本校样题分值结构命制仿真卷，限时手写拍照按采分点批改估分。

### 五大实战升级机制

- **跨会话学习档案（`study_profile.md`）**：实时沉淀各章通关状态与个人真实错因（见 [示例档案](./examples/sample_study_profile.md)），彻底解决长对话压缩（`/compact`）或开新窗口“失忆”痛点。
- **大 PDF 样张先行**：超过 15 页的文档强制先编 1–2 页样张做网格视觉质检，确认无溢出、不拆卡再出全册，杜绝整本返工。
- **难点防卡死分流**：单章连错 2 次或学生反馈“完全看不懂”时，自动触发生成《专题保姆级图解秘籍 PDF》，并支持先绕过主线保总分、最后回头攻坚。
- **平台抓取三级降级梯队**：本地直读 → 接管本机已登录浏览器（MEOL 遵循 8.5 秒完整落盘防中断规范）→ 遇验证码/改版立刻优雅转交手动另存接管，不死磕不违规。
- **全平台零痛点视觉质检**：Windows 端零第三方依赖（基于内置 `.NET System.Drawing`），macOS / Linux 自动回退至 Pillow，一键拼出高清网格图供 Agent 目视验收每一页。

---

## 4. 快速安装与使用（支持主流 AI Agent）

### 方式 A：直接克隆并复制到对应 Agent 全局 Skills 目录

```bash
git clone https://github.com/GEM08160119/stem-exam-sprint-skill.git
```

然后把 `skills/stem-exam-sprint/` 文件夹复制到你所用 AI Agent 的 Skills 目录即可自动生效：

| AI Agent 客户端 | 全局 Skills 目录（所有项目生效） | 单项目局部目录 |
| :--- | :--- | :--- |
| **Antigravity** | `~/.gemini/config/skills/stem-exam-sprint/` | `.agents/skills/stem-exam-sprint/` |
| **Claude Code** | `~/.claude/skills/stem-exam-sprint/` | `.claude/skills/stem-exam-sprint/` |
| **Codex** | `~/.agents/skills/stem-exam-sprint/` | `.agents/skills/stem-exam-sprint/` |
| **Gemini CLI** | `~/.gemini/skills/stem-exam-sprint/` | `.gemini/skills/stem-exam-sprint/` |
| **OpenCode** | `~/.config/opencode/skills/stem-exam-sprint/` | `.opencode/skills/stem-exam-sprint/` |

### 环境前置要求

- **Python 3.8+**（解析脚本纯标准库零依赖；macOS / Linux 拼图功能需 `pip install pillow` 或 `uv run --with pillow`）
- **TeX Live / MiKTeX**（含 `xelatex` 与 `pdftoppm`，用于编译中文护眼 LaTeX PDF 与渲染视觉质检图）

### 自然语言触发示例

安装完成后，在任意课程文件夹直接对你的 AI Agent 说：

- **零基础全流程冲刺**：“还有 5 天考《材料力学》闭卷期末，文件夹里有课件和习题册，帮我启动全套期末冲刺计划！”
- **单点生成习题册解析**：“把文件夹里的习题册做成带原题和老师重点标注的护眼 LaTeX 解析 PDF。”
- **单点解析 MEOL 在线测试**：“帮我解析已保存的高校 MEOL 在线测试网页，去乱码提取原图，生成带期末考频分级的解析 PDF。”
- **互动陪跑与拍照批改**：“用互动陪跑模式带我过第 5 章弯曲应力，出两道母题我手写拍照发你批改。”
- **考前终极收官**：“根据我的学习档案生成专属期末冲刺笔记 + 必考计算大题模板，再出一套闭卷仿真模拟卷。”

---

## 5. 内置 CLI 工具脚本速查

两个脚本均支持直接通过 `python` 或 `uv run` 运行，详细报告写入 JSON 文件以保持终端输出简洁：

```bash
# 1) 双轮 XeLaTeX 编译与日志零错审计（Overfull / 缺字 / 未定义引用）
python skills/stem-exam-sprint/scripts/tex_build_check.py build \
  --tex ./work/main.tex \
  --output ./work/build_report.json

# 2) 全页渲染并拼高清视觉质检网格图
python skills/stem-exam-sprint/scripts/tex_build_check.py preview \
  --pdf ./work/main.pdf \
  --output-dir ./work/preview \
  --cols 4 --rows 3 --dpi 130

# 3) 校验并同步成品 .pdf + .tex 到目标课程文件夹
python skills/stem-exam-sprint/scripts/tex_build_check.py deliver \
  --tex ./work/main.tex \
  --pdf ./work/main.pdf \
  --dest-dir ./my_course \
  --basename Course_Sprint_Guide \
  --output ./work/deliver_report.json

# 4) 解析已另存的高校 MEOL 完整网页（去乱码 + 剥离历史作答 + 抢救 base64/.jsp 原图）
python skills/stem-exam-sprint/scripts/meol_parse.py parse \
  --raw-dir ./online_tests/raw \
  --fig-dir ./online_tests/figs \
  --output ./online_tests/parsed_tests.json

# 5) 将提取出的原图拼成带文件名标签的高清看图拼版
python skills/stem-exam-sprint/scripts/meol_parse.py sheet \
  --fig-dir ./online_tests/figs \
  --output-dir ./online_tests/sheets \
  --per-sheet 8
```

---

## 6. 仓库目录结构

```text
stem-exam-sprint-skill/
├── README.md                                        # 中文说明文档
├── README_EN.md                                     # English documentation
├── LICENSE                                          # MIT 开源协议
├── .gitignore
├── assets/                                          # 真实产出效果展示图
│   ├── demo_online_test_card.png
│   ├── demo_cheatsheet_visual.png
│   └── demo_sprint_note.png
├── examples/
│   └── sample_study_profile.md                      # 跨会话学习档案示例
└── skills/
    └── stem-exam-sprint/
        ├── SKILL.md                                 # Skill 主控指令手册
        ├── references/
        │   ├── latex_style_snippets.md              # 护眼色板、署名框与不拆卡参考片段
        │   ├── meol_capture_playbook.md             # 高校 MEOL 平台抓取与降级手册
        │   └── study_profile_template.md            # 跨会话学习档案模板
        └── scripts/
            ├── tex_build_check.py                   # 跨平台 XeLaTeX 编译审计与网格预览脚本
            └── meol_parse.py                        # 高校 MEOL 在线测试解析与拼图脚本
```

---

## 7. 个性化定制

只需打开 `skills/stem-exam-sprint/references/latex_style_snippets.md`：
- 将 `<Your Name>` 替换为你自己的署名；
- 修改 `AuthorDark` / `AuthorBorder` / `AuthorBg` 的十六进制色值即可切换专属主题色（内置默认为淡藤萝紫 `#8E74BC`）。

---

## 8. 致谢与协议

- **原作者**：**G.E.M.Tao**（提炼自西北农林科技大学机电学院《材料力学》实战期末冲刺工作流）
- **开源协议**：本项目基于 [MIT License](./LICENSE) 开源，欢迎 Star、Fork 与 PR 适配更多高校教学平台与学科宏包！
