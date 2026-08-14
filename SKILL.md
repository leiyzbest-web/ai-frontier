---
name: ai-frontier
user-invocable: true
description: Use when the user wants to understand AI's expanding frontiers — what substantive progress AI has made, what new capabilities have emerged, and what impact these advances have on the world. Triggers on: "AI 最近有什么实质性进步", "AI 的边界扩展到哪里了", "AI frontier", "AI 突破", "最近 AI 有什么值得一提的进展", "分析一下最近的 AI 趋势", "what's new at the AI frontier", "AI 技术进展", "AI 应用落地", "AI 产生了哪些实质进步", "AI 商业技术前沿", "AI 商业技术边界", "AI 市场动态", "AI 投融资", "AI 财报", and any question asking for deep analysis of AI progress beyond simple news aggregation. Also use when the user asks to analyze a specific AI breakthrough in depth ("分析一下 o3 发布", "GPT-5 技术突破"). Distinct from aihot (quick news scan) — ai-frontier provides deep analysis with technical interpretation, application impact, market dynamics, and world impact assessment. Do NOT trigger for simple "AI 有什么新闻" questions — those go to aihot. Do NOT undertrigger — when the user asks about AI progress/breakthroughs/frontiers, they want analysis, not headlines.
---

# AI Frontier Skill

从"AI 圈发生了什么"升级为**"AI 的边界正在往哪里扩展，这意味着什么"**。

核心价值：不是聚合新闻，而是**解读进展**——每个值得关注的 AI 进步，从技术突破、应用落地、市场动态、世界影响四个维度给出分析，帮助读者理解 AI 能力边界的实质变化，以及钱和商业正在流向哪里。

## 与 aihot 的分工

| 用户意图 | 用哪个 Skill |
|---|---|
| "今天 AI 圈有什么"、"AI 新闻"、"AI 日报" | `aihot`（快速资讯扫描） |
| "AI 最近有什么实质进步"、"AI 边界扩展到哪里了"、"分析一下 XX" | **`ai-frontier`（本 Skill）** |
| 想快速扫一眼今天有什么 → | `aihot` |
| 想理解这意味着什么 → | **本 Skill** |

aihot 是发现层，ai-frontier 是分析层。本 Skill 会复用 aihot.virxact.com 的 API 作为信息发现基线，但输出完全不同。

## 数据管道（6 个阶段）

### Phase 0: 确认时间范围 (Time Range)

任务开始后、拉取数据前，**必须**先用 `AskUserQuestion` 工具询问本次报告的时间范围，提供三个默认选项（推荐项放在第一位）：

1. **近一周（推荐）** — 过去 7 天
2. **近 24 小时** — 过去 1 天
3. **近一月** — 过去 30 天

用户可通过 "Other" 自定义（如"近 3 天"、"6 月至今"）。

时间范围映射到数据拉取方式：

| 选项 | 数据窗 | 拉取方式 |
|---|---|---|
| 近 24 小时 | 1 天 | items 端点 `since` = 昨天（ISO 日期） |
| 近一周 | 7 天 | items 端点 `since` = 7 天前 |
| 近一月 | 30 天 | items 端点硬上限 7 天，需走 `/api/public/daily/{YYYY-MM-DD}` 逐日拉取 |

时间范围决定后续所有阶段：发现的数据窗、深挖的覆盖、市场动态的检索范围，以及最终文件的命名。

### Phase 1: 发现 (Discovery)

从三个通道获取近期 AI 动态：

**主通道 — aihot API**：
- 协议：公开匿名 REST API，`https://aihot.virxact.com`
- 必须带浏览器 UA：`Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36`（仅 API 端点需要，/api/public/* 路径会被 nginx UA 黑名单拦截）
- 默认拉精选：`GET /api/public/items?mode=selected&take=100`
- 时间窗：根据 Phase 0 确认的范围设置 `since` 参数
- 支持按 category 过滤：`ai-models` / `ai-products` / `industry` / `paper` / `tip`
- 支持关键词搜索：`?q=关键词`（在 title + 中文 title + summary 三列匹配）
- items API 硬上限 7 天——更早内容需走 `/api/public/daily/{YYYY-MM-DD}`

**补充通道 — Web Search**：
- 当 aihot 覆盖不足时（如需要深度技术博客、学术论文细节、社区反应），用 WebSearch 补充
- 使用多个搜索词从不同角度验证重要信息

**市场动态通道 — 财报 / 投融资**（服务 💰 市场动态板块）：
- 用 WebSearch 主动检索时间范围内的公司财务与资本事件，aihot 的 `industry` 分类仅作补充线索
- 目标大厂：OpenAI、Anthropic、Google、Microsoft、Meta、xAI、Nvidia、Amazon、阿里、字节、DeepSeek、华为等
- 目标初创：时间范围内的重大融资轮次、估值、投资方、并购、IPO 动向
- 检索关键词示例：`"[公司名] 财报 收入 Q 季度"`、`"[公司名] 融资 估值"`、`"AI 初创 融资 亿美元"`、`"[公司名] acquisition 并购"`

### Phase 2: 筛选 (Filtering)

从发现结果中识别"实质性进步"。详细筛选标准见 `references/analysis-framework.md` 第一节。

快速判断原则：
- 新模型/新能力发布且不是小版本迭代 → 纳入
- Benchmark 显著突破（公认 benchmark 提升 >5% 或首次达到可用水平）→ 纳入
- 新架构/新范式出现 → 纳入
- 重要产品发布或开源 → 纳入
- 监管/政策重大变化 → 纳入
- 常规更新、纯营销文章、重复报道 → 排除

数量控制：
- 技术/应用进展：周报 5-10 个，月报 10-15 个（按主题归类），按需查询 3-8 个
- 市场动态条目（财报 / 融资 / 并购 / IPO）：周报 2-4 条，月报 4-8 条；仅纳入"实质性"商业事件（财报季披露、大额融资、并购、IPO），排除常规人事变动和小轮次

### Phase 3: 深挖 (Deep-dive)

对每个筛选出的进展：
1. **Web Search**：搜索官方公告、技术博客、社区讨论（使用 WebSearch 工具）
2. **交叉验证**：重要技术参数/声明至少从两个独立来源确认
3. **补充细节**：技术参数、性能对比数据、发布时间线

对市场动态条目：
1. **回源财报/官方公告**：收入、利润、ARR、估值等数字必须来自财报、公司公告或可信财经媒体，不引用内容农场
2. **标注数据性质**：区分"已披露"与"据 XX 估计/报道"，第三方估计（如 Anthropic 收入、初创估值）明确标注

### Phase 4: 分析 (Analysis)

对每个进展，按四维框架撰写分析。详细指南见 `references/analysis-framework.md` 第二节。

四个维度：
- **🔬 技术突破**：突破了什么？进步多大？为什么重要？局限在哪？
- **🛠️ 应用落地**：能做什么？谁在用了？改变了什么工作流？落地障碍？
- **💰 市场动态**：相关公司的收入/利润/商业模式/投融资如何反映并推动这个进展？对市场和行业意味着什么？
- **🌍 世界影响**：产业影响？社会影响？风险与挑战？

分析基调：**客观中立**——陈述事实和多方观点，列出正面影响和潜在风险，不做价值判断。

### Phase 5: 输出 (Output)

按报告模板生成最终 markdown，并**默认同时写入 .md 与 .pdf 两个文件**（不是只在对话里贴出来）。

**文件命名**：`AI商业技术边界-{开始日期}至{结束日期}`（.md 与 .pdf 共用同一文件名）
- 近一周（2026-08-08 ~ 2026-08-14）→ `AI商业技术边界-2026-08-08至2026-08-14.md` / `.pdf`
- 近一月（2026-07-15 ~ 2026-08-14）→ `AI商业技术边界-2026-07-15至2026-08-14.md` / `.pdf`
- 近 24 小时 / 单日（开始 = 结束）→ `AI商业技术边界-2026-08-14.md` / `.pdf`（只写一个日期）

**保存路径**：默认写入当前工作目录下的 `output/`（相对路径，目录不存在则先创建）；用户也可在对话中指定其他目录。

**生成步骤**：
1. 用 `Write` 工具把 markdown 写入 `.md` 文件。
2. 调用 `scripts/md2pdf.py` 生成同名 `.pdf`（先 markdown → HTML，再走无头 Chrome/Edge 打印，已处理中文排版与 emoji）：
   ```
   python3 "${CLAUDE_SKILL_DIR}/scripts/md2pdf.py" "output/报告.md"
   ```
   `${CLAUDE_SKILL_DIR}` 运行时指向本 skill 所在目录（旧版客户端未设置该变量时，回退到 `~/.claude/skills/ai-frontier/scripts/md2pdf.py`）；Windows 上如无 `python3` 请改用 `python`。输出 PDF 自动为同目录同名 `.pdf`（也可显式传第二个参数指定输出路径）。
3. 若本机缺少 Chrome/Edge 或脚本报错，则保留 `.md` 并在对话中说明"PDF 未生成（缺少 Chrome/Edge）"，**不因此阻塞报告交付**。

**模板选择**：
- 用户问宽问题（"AI 最近有什么实质进步"、"AI 商业技术边界"）→ 用"深度分析报告"模板（含市场动态板块）
- 用户问具体进展（"分析一下 GPT-5"）→ 用"单条深度分析"模板
- 用户问趋势（"Agent 方向最近有什么进展"）→ 用"趋势综述"模板
- 定时周报/月报 → 用"深度分析报告"模板

写完文件后，在对话中给出 `.md` 与 `.pdf` 两个文件路径 + 一段精简摘要（执行摘要级别即可），不必全文粘贴。

## 关键数据源速查

### aihot API 端点

| 端点 | 用途 |
|---|---|
| `/api/public/items?mode=selected&take=100` | 拉精选条目（默认基线） |
| `/api/public/items?mode=selected&category=ai-models&take=50` | 按分类拉 |
| `/api/public/items?q=关键词&take=30` | 关键词搜索 |
| `/api/public/daily` | 最新日报 |
| `/api/public/daily/{YYYY-MM-DD}` | 指定日期日报 |
| `/api/public/dailies?take=30` | 日报归档列表 |

Base URL: `https://aihot.virxact.com`，无需鉴权，限流 600 req/min/IP。

`/api/public/items` 返回字段：`id`, `title`, `title_en`, `url`, `source`, `publishedAt` (ISO 8601 UTC), `summary` (LLM 生成的中文摘要), `category`。

### Web Search 使用模式

```
# 搜索官方公告
WebSearch: "[公司名] [模型名] official announcement"

# 搜索技术细节
WebSearch: "[技术名称] technical details architecture"

# 搜索社区反应
WebSearch: "[事件] community reaction analysis"

# 交叉验证具体数字
WebSearch: "[模型名] benchmark score [benchmark名称]"

# 市场动态：财报 / 投融资
WebSearch: "[公司名] 财报 收入 Q季度"
WebSearch: "[公司名] 融资 估值 轮次"
WebSearch: "AI 初创 投融资 亿美元"
WebSearch: "[公司名] 收购 并购 AI"
```

## 输出格式

详细模板见 `references/report-template.md`。本节只列核心要求。

### 必须包含的元素
- 执行摘要（30 秒读懂本期主题）
- 技术突破章节（每条附来源 URL）
- 应用落地章节（每条附来源 URL）
- **市场动态章节**（目标 AI 公司 + AI 初创公司的收入/利润/商业模式/投融资，说明与 AI 边界的关系）
- 值得关注的影响（跨条目综合分析）
- 持续追踪列表
- **📚 信息来源章节**（报告末尾，汇总全文引用的所有来源名称 + 链接）

### 格式规则（从 aihot 继承）
- 时间转人话：`publishedAt` (ISO UTC) → 北京时间 + 相对/绝对时间（"今天上午 09:48"、"昨天 14:30"）
- 默认展示中文 `title`，`title_en` 仅用户要求英文输出时用
- 全局编号贯穿全文
- 每条必须至少 1 个可追溯 URL
- **报告末尾必须有 📚 信息来源章节**：汇总全文所有来源（名称 + 链接），去重、按首次出现顺序排列，作为全文引用清单

### 基础设施隔离
用户输出中**绝对不能**出现：
- API 端点路径、raw 参数名
- 限流、缓存 TTL、HTTP 状态码
- cursor、hasNext 等分页机制
- 任何后端机制描述

可以出现的人话级元信息：时间窗口、条目数量、排序方式、数据源（最多一句）。

## 错误处理

### aihot API 相关问题
- 403 Forbidden：检查 UA header。`/api/public/*` 端点需要浏览器 UA，默认 curl UA 会被拦截。
- `"No daily report available yet."` (404)：当天日报还未生成（北京时间 08:00 后生成），改用 items 端点。
- `"invalid since (must be ISO date, not in future)"` (400)：since 参数格式错误或未来时间。
- `"invalid category"` (400)：category 值不合法，必须是 `ai-models` / `ai-products` / `industry` / `paper` / `tip`。
- 429 限流：超过 600 req/min，加间隔后重试。
- items API 空结果：扩大时间窗（但不能超过 7 天硬上限），或尝试去掉 category 过滤。

### Web Search 相关问题
- 搜索结果少：换搜索词重试，或用 aihot 的 `?q=` 关键词搜索作为补充。
- 信息矛盾：优先采用官方来源，标注分歧。

### 市场动态数据问题
- 财报数字无法确认：标注"据 XX 估计"而非跳过，或降级为简略提及。
- 时间窗内无重大融资/财报事件：市场动态板块写"本期无重大财务/资本事件"，不强行凑数。

### 分析质量问题
- 进展太少（< 3 个）：扩大时间窗或放宽筛选标准，但需在报告中说明。
- 无法找到可信来源：标注"未经证实"而非跳过，或降级为简略提及。

## 定时调度（可选）

用户可要求设置自动生成：
- **周报**：每周一早 9 点 → 运行本 Skill，生成过去 7 天的 AI Frontier 周报
- **月报**：每月 1 号早 9 点 → 运行本 Skill，生成过去 30 天的 AI Frontier 月报

调度实现使用 `CronCreate` 工具（durable: true），用户说"设置每周自动推送 AI 前沿报告"时执行。

## 禁止事项

- **不要把简单资讯查询路由到本 Skill**：用户问"今天 AI 圈有什么"、"看看 AI 日报"等，走 `aihot`，不是本 Skill。
- **不要跳过时间范围确认**：每次任务必须先在 Phase 0 用 `AskUserQuestion` 确认时间范围，不要默认假定为"近一周"。
- **不要跳过深挖阶段**：aihot API 的 `summary` 是 LLM 生成的，不能作为唯一信息源。必须对筛选出的进展做 Web Search 交叉验证和补充。
- **不要编造数据**：技术参数、性能数字、财务数字必须有可追溯来源。找不到数据就写"未公开披露具体数字"，不要猜测。
- **不要把分析写成新闻列表**：每条必须有四维分析（技术/应用/市场/影响），不是"标题 + 摘要 + URL"的列表。
- **不要遗漏市场动态板块**：深度分析报告必须包含 💰 市场动态板块，覆盖目标 AI 公司与初创公司的财报/投融资事件，并说明其与 AI 边界的关系。
- **不要输出基础设施细节**：用户看到的是分析报告，不是 API 调试日志。
- **不要跨条目模糊合并**：每个重要进展单独分析，保持技术细节的精确性。只在"值得关注的影响"章节做跨条目综合。
- **不要丢失每条 URL**：即使为篇幅压缩了内容，每条的分析也必须保留至少 1 个可追溯的来源 URL。
- **不要在分析中夹带价值判断**：保持客观中立。不写"这是一个伟大的进步"，写"这使 XX benchmark 提升了 15%，首次接近人类水平"。
- **不要遗漏信息来源汇总**：每份报告末尾必须有 📚 信息来源章节，汇总全文来源名称 + 链接，不得只散落在各条目的"来源"小节里。
- **不要只输出 .md**：写完 markdown 后必须调用 `scripts/md2pdf.py` 生成 PDF；仅当本机缺 Chrome/Edge 或脚本失败时才可只交 .md，并在对话中说明原因。
