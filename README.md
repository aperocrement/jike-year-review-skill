# 即刻年度总结九图 Skill (`jike-year-review`)

把任意即刻用户一整年的动态，变成一套**有温度、无 AI 味、零切字、每张右下角都能扫码直达原动态**的「即刻 YYYY BEST NINE」年度九图。

## 为什么做这个 Skill

普通 AI 做的年终总结图有 4 个通病：写实油画 AI 感重、爱用柱状图和宋体、发到即刻九宫格被裁得只剩半行字、文案全是“复盘/成长/破局”的 PPT 腔。

这套 Skill 把真机实测踩完的坑全部固化成了规则：
- **即刻专属黄金画幅 (`1200 × 2040`, `1:1.7`)**：点开全屏不撞灵动岛、不截断底部头像和二维码。
- **中央 `1:1` 安全画框**：发到即刻缩略成九宫格时，每一格都是一张完整温柔的扁平插画小画，**绝不露半截被腰斩的文字**；渲染时自动附带一张 `jike_feed_preview_3x3.png` 提前预览信息流效果。
- **扁平有机治愈美学**：纯无衬线黑粗体 + 圆滑有机轮廓（正圆、拱门、卵石、波浪）+ 温暖扁平小人剪影 + Riso 细颗粒纸感，拒绝柱状图、毛玻璃白盒子和廉价 Emoji。
- **右下角真实可扫二维码**：内置正版即刻黄蓝 Logo，每张右下角自动生成对应原动态（`m.okjike.com/originalPosts/<id>`）或主页的二维码，长按直达原帖。
- **反 AI 文案腔**：先挖全年真实动态，再用朋友聊天的大白话串联你自己的原句。

## 目录结构

```text
jike-year-review/
├── SKILL.md                    # 核心工作流与审美铁律（AI Agent 自动读取）
├── README.md                   # 本说明
├── assets/
│   └── jike_logo.png           # 正版即刻黄蓝 Logo
├── references/
│   └── design_system.md        # 画幅安全区、色彩板、有机轮廓与视觉质检清单
├── examples/
│   └── sample_spec.json        # 9 图渲染配置模板
└── scripts/
    ├── fetch_user_year.py      # 拉取指定即刻用户的全年动态与头像（配合 jike skill）
    ├── analyze_year.py         # 一键统计全年发帖节奏、高峰月、深夜数与 Top 高赞
    └── render_best_nine.py     # 无头 Chrome 高清渲染 + 自动生成二维码 + 1:1 信息流预览
```

## 快速安装

**方式 1（最省事）**：直接把仓库链接发给你的 AI Agent（Antigravity / Claude Code / Codex / Cursor），说：
> 「帮我安装这个 skill：`https://github.com/aperocrement/jike-year-review-skill`」

**方式 2（手动克隆）**：复制到你的 Agent 全局 skills 目录即可生效：

```bash
# Antigravity / 通用 Agents
git clone https://github.com/aperocrement/jike-year-review-skill.git ~/.agents/skills/jike-year-review

# Claude Code
git clone https://github.com/aperocrement/jike-year-review-skill.git ~/.claude/skills/jike-year-review
```

安装 Python 依赖（如尚未安装）：

```bash
pip install playwright pillow "qrcode[pil]" requests
```

> 如需直接拉取即刻在线动态，建议配合即刻登录技能 `jike` 使用（设置环境变量 `JIKE_ACCESS_TOKEN` 与 `JIKE_REFRESH_TOKEN`）。

## 怎么用

装好后直接对你的 AI 说：

> 「用 `jike-year-review` 帮我做一套 2026 即刻年度总结九图，我的即刻主页是 `https://web.okjike.com/u/你的ID`」

AI 会自动走完：**拉取并分析全年动态 → 简短对齐主题与隐私边界 → 设计 9 张分镜 → 渲染高清图并做全屏 + 1:1 九宫格双图视觉质检 → 交付成图**。
