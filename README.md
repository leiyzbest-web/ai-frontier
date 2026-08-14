# ai-frontier — AI 商业技术前沿深度分析 Skill

从「AI 圈发生了什么」升级为「**AI 的边界正在往哪里扩展，这意味着什么**」。

一个 Claude Code skill：自动检索近期的 AI 实质进展，从技术突破、应用落地、市场动态、世界影响四个维度做深度分析，输出 Markdown + PDF 双格式报告（默认中文）。

## 特性

- **四维分析框架**：🔬 技术突破 / 🛠️ 应用落地 / 💰 市场动态 / 🌍 世界影响
- **完整数据管道**：发现 → 筛选 → 深挖（交叉验证）→ 分析 → 输出
- **双格式输出**：`.md` + `.pdf`，中文排版开箱即用
- **来源可追溯**：每条分析附来源 URL，报告末尾自动汇总全部信息来源
- **客观中立**：事实与观点分离，数字必有出处，杜绝编造

## 安装

把本仓库 clone 到 Claude Code 的用户 skill 目录：

```bash
git clone https://github.com/leiyzbest-web/ai-frontier ~/.claude/skills/ai-frontier
```

Windows（Git Bash / PowerShell 同理，目标是用户目录下的 `.claude\skills\ai-frontier`）：

```bash
git clone https://github.com/leiyzbest-web/ai-frontier "$HOME/.claude/skills/ai-frontier"
```

安装后重启 Claude Code，即可使用：

- 直接说「AI 最近有什么实质进步」「分析一下 XX 模型」「AI 边界扩展到哪里了」等，skill 会自动触发
- 或手动输入 `/ai-frontier`

## 依赖

| 依赖 | 说明 |
|---|---|
| Python 3.8+ | PDF 转换脚本用 |
| `markdown` 库 | `pip install markdown` |
| Chrome 或 Edge | PDF 生成用无头打印；Windows 自带 Edge，macOS/Linux 装 Chrome 即可 |

> 缺 Chrome/Edge 或 `markdown` 时，报告仍会生成 `.md`，仅跳过 `.pdf`，不阻塞交付。
>
> **无需安装 aihot skill**——本 skill 直接调用公开的 aihot.virxact.com API 获取信息基线，完全自包含。

## 使用方法

触发后 skill 会先询问时间范围（近 24 小时 / 近一周 / 近一月，或自定义），随后自动完成检索、交叉验证与分析。

输出文件默认写到当前工作目录下的 `output/`：

- `AI商业技术边界-{开始日期}至{结束日期}.md`
- `AI商业技术边界-{开始日期}至{结束日期}.pdf`

## 目录结构

```
ai-frontier/
├── SKILL.md                      # skill 定义与数据管道说明
├── references/
│   ├── analysis-framework.md     # 筛选标准 + 四维分析框架 + 反幻觉规则
│   └── report-template.md        # 三种报告模板 + 输出格式规则
└── scripts/
    └── md2pdf.py                 # Markdown → PDF（中文排版，无头浏览器打印）
```

## 数据来源与免责声明

信息基线来自公开聚合源 [aihot.virxact.com](https://aihot.virxact.com)，深度分析基于公开来源的交叉验证（官方公告、技术博客、可信媒体）。报告中的分析观点仅代表基于公开信息的解读，不构成投资或决策建议。

## License

[MIT](LICENSE)
