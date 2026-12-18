# Job Hunt Workflow

一套给**博士 / 博后找工业界岗位**用的 AI-assisted workflow，由 Python、Claude Code
和 Obsidian 组成。除了配置里的关键词，其余和领域无关。

整个求职过程拆成五个模块，由七个 Claude skill 和一套 Python 脚本支撑：

```
①  Company Database  →  ②  Job Screening   →  ③  Job Application  →  ④  Networking      →  ⑤  Interview Prep
    公司库                  & Tracking             改 resume              LinkedIn               一个文件夹
                            抓取+判断              Self-assessment        Informational Interview
                            看板+追踪
                                ▲                      │                      │                      │
                                └──────────────────────┴──────────────────────┴──────────────────────┘
                                                改状态,回流到 Job Tracker
```

Python 负责抓取、去重、粗筛和生成看板；Claude 负责读完整 JD 做匹配判断、改申请材料、
写 networking 文案和搭面试准备材料；Obsidian 用来存整个过程里的笔记和文件。

**设计原则**：重复性的数据处理交给 Python，需要理解上下文的任务交给 LLM；
人际交流和最终决策由你自己完成，AI 提供辅助和模板。

这是我自己找工作的过程里慢慢搭起来的。分享出来当个起点，省得每个人都从零开始。

---

## 这套东西建完长什么样

所有信息都落在一个 Obsidian vault 里。文件夹按五个模块的使用顺序排：

```
JobHunt-Vault/
├─ Research/                   01  公司库(Company-List-<profile>.md,含 ATS token)
├─ Jobs/                       02  抓来的岗位,一岗一篇笔记,文件名带编号
├─ Dashboards/                 02  Home.md 入口 + 每周一张 Weekly Dashboard
├─ Tracker.md                  02  Job Tracker,只列投过的
├─ Templates/                  03  每个 profile 两份 master(resume + cover letter)
├─ Applications/               03  投过的岗位,每家一个文件夹(改稿 + Self-assessment)
├─ Informational Interview/    04  cold message / 聊天笔记模板 + Outreach-Tracker
└─ Interview Prep/             05  面试准备
   ├─ 00-Templates/            通用面试材料(Master Templates)
   └─ <方向>/<公司> - <职位>/   每收到一个面试邀请就建一个文件夹
```

`Jobs/`、`Dashboards/`、`Tracker.md` 由脚本自动生成；其余是你和 Claude 一起往里填的。

每周的 Weekly Dashboard 长这样——按 Fit 星级排序，一行一个岗位，直接点 apply：

![Weekly Dashboard](docs/img/weekly-dashboard.png)

---

## Quick Start

**需要装**

- **Python 3.10+** —— 跑抓取脚本
- **[Obsidian](https://obsidian.md/)** —— 看笔记和看板（本质是一堆 Markdown，
  用别的编辑器也能看，但 `[[链接]]` 点不动）。**不需要装任何社区插件**
- **[Claude Code](https://claude.com/claude-code)** —— 跑 skills

**装**

**1. 如果你用的是 Bash / Git Bash**（Mac、Linux 或 Windows Git Bash）

```bash
git clone https://github.com/amelia-lab-99/job-hunt-workflow.git
cd job-hunt-workflow
pip install -r requirements.txt
cp config.example.yaml config.yaml
mkdir -p .claude/skills && cp -r skills/* .claude/skills/
```

**2. 如果你用的是 Windows PowerShell**

```powershell
git clone https://github.com/amelia-lab-99/job-hunt-workflow.git
cd job-hunt-workflow
python -m pip install -r requirements.txt
Copy-Item config.example.yaml config.yaml
New-Item -ItemType Directory -Force .claude\skills | Out-Null; Copy-Item -Recurse skills\* .claude\skills\
```

> 最后一行把 skills 复制到 `.claude/skills/`，Claude Code 才会加载。
> 这样放是**项目级** skill，只在这个文件夹里生效；想在任何地方都能用，
> 就复制到你账号的 skills 目录。

**配**

编辑 `config.yaml`，三个地方要换成你自己的（文件里标了 `← 改这里`）：

1. **`profiles`** —— 你的求职方向，各自的搜索词和技能关键词
2. **`sources.ats`** —— 你想盯的公司的 ATS token
3. **`output.vault_path`** —— Obsidian vault 的绝对路径

每一项具体怎么填、哪些写法会抓不到东西，见
**[docs/02 → 配置 `config.yaml`](docs/02-job-screening-tracking.md#配置-configyaml三个必填项)**。

**跑**

```bash
python -m src.main                      # 抓取 + 生成看板
python -m src.setstatus ABC-08 applied  # 改状态 + 刷新看板
python -m src.tracker                   # 只刷新看板
```

Windows 下双击 `run_weekly.bat` 即可，也可以用任务计划程序设成每周自动跑
（`setup-schedule.ps1`）。

在 Claude Code 里：

```
/jobhunt-fetch-and-rank      跑一下本周:抓取 + 读全文判断
/jobhunt-tailor ABC-08       查公司 + 给 resume / cover letter 修改建议
/jobhunt-interview-prep      拿到面试了,搭准备文件夹
```

> **定时任务只跑 Python 那一段**（抓取、粗筛、生成看板）。读 JD 和评级要你自己
> 在 Claude Code 里说一句 `/jobhunt-fetch-and-rank`，不会自动发生。

---

## 五个模块

贯穿五个模块的一个概念是 **profile**（一个求职方向）——公司库、搜索词、
master resume、面试文件夹都按它分。它在
[docs/01 → 先说一个概念：profile](docs/01-company-database.md#先说一个概念profile) 里讲。

### [01｜Company Database](docs/01-company-database.md)
行业调研与公司数据库建立 · `jobhunt-company-database`

先有公司名单，再定期去看它们在招什么。这一步给的不是现成名单，是**怎么建**。
产出一张表，其中 **ATS** 那一列（`greenhouse:example-a` 这种）是模块 02 的抓取配置要用的。

### [02｜Job Screening & Tracking](docs/02-job-screening-tracking.md)
岗位收集、匹配筛选与进度管理 · `jobhunt-fetch-and-rank`

把公司库变成每周更新的 Weekly Dashboard，并且以岗位笔记作为申请状态的唯一数据来源。
抓取粗筛是 Python，读 JD 做判断是 skill，但对你只是一条命令。
产出：一条岗位一篇笔记 + Weekly Dashboard + 一张从投递到 offer 的 Job Tracker。

### [03｜Job Application](docs/03-job-application.md)
个性化申请材料准备 · `jobhunt-tailor`

先查公司，再改材料。基础是每个 profile 两份 master（Master Resume 是素材库不是简历，
Master Cover Letter 定写法和语气）。默认**只给「Was → Should be」的修改建议，
不生成成品文件**，另外落一份 Self-assessment（`match-notes.md`），模块 05 要用。

### [04｜Networking](docs/04-networking.md)
LinkedIn Outreach 与 Informational Interview · `jobhunt-info-coldmessage` · `jobhunt-info-prep` · `jobhunt-info-thankyou`

整套流程里最依赖你自己出面的一步。三个 skill 对应三个动作：写 cold message、
聊之前准备、聊完发 thank-you letter。两个回流：聊到的新公司回到模块 01，
团队实际在做什么喂给模块 05。

> Networking 在投递之前或之后都可以做，不必按模块编号的顺序走。

### [05｜Interview Preparation](docs/05-interview-preparation.md)
面试准备与可复用知识库建立 · `jobhunt-interview-prep`

面试前只打开一个文件夹。两层结构：`00-Templates/` 是 Master Templates（通用版本，
不直接用），每收到一个面试邀请就建一个公司文件夹，从里面复制并裁剪。
每家公司另外生成 Study-Materials 三份和一页公司专属页。

---

## Repository Structure

```
docs/                     五个模块的文档
skills/                   七个 Claude skill
src/                      抓取、打分、生成看板的代码
config.example.yaml       配置模板
JobHunt-Vault/            空的 Obsidian vault 骨架,模板已在位置上
JobHunt-Vault/Applications/   申请材料往这里放(已 gitignore)
LICENSE                   MIT
```

---

## Limitations & Privacy

**不保证能抓到所有岗位。** 主力是各公司 ATS 的公开职位板，聚合站只是补漏且有限流；
ATS token 填错会被静默跳过。所以这套东西是**补充** LinkedIn 之类的渠道，不是替代。

**成本**：抓取是纯 Python，不花钱；判断跑在 Claude Code 上，不需要自己配 API key，
但会消耗你的 Claude 订阅额度——不等于完全免费。

**AI 判断有局限。** 三档评级是基于 JD 全文的推理，不是事实；招聘信息可不可信
（反复重发、长期未关、描述含糊）只能提示值得核实，不能下结论。最终投不投是你的决定。

**哪些要手动做**：公司库里的 ATS token 要你自己贴进 `config.yaml`（扩充了公司库
不等于抓取范围自动变大）；申请材料的最终修改和投递；connect、聊天、发消息。

**不在这个仓库里的**：第 04 步提到的 Chrome extension（和 Claude Code 是分开的两套东西）。

---

## 两个设计上的取舍

**关键词只做粗筛，判断交给读全文。** 抓取阶段的关键词故意放宽，目的只是把几百条
缩到几十条。**不要在 `exclude_title_terms` 里加领域否决词**——关键词看不出上下文，
一个 JD 里顺带出现的词就会让完全不相关的岗位被误判。真正判断「这是不是我的岗」
由 `jobhunt-fetch-and-rank` 读完整 JD 完成。

**申请材料默认只给建议，不生成成品。** 而且有条硬过滤：**纯换词不输出**——一条建议
必须加了 JD 关键词、去掉了对方不在意的领域包装、或补了真实但漏写的事实，三者之一。

---

## License

[MIT](LICENSE)
