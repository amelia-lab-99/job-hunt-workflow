# 02｜Job Screening & Tracking
岗位收集、匹配筛选与进度管理

把第 01 步的公司库变成**每周更新的 Weekly Dashboard**，并且用岗位笔记来记录申请状态。

---

## 怎么用

把 `skills/jobhunt-fetch-and-rank/` 复制到项目的 `.claude/skills/` 下，
配好 `config.yaml`（见下面），然后在 Claude Code 里：

```
/jobhunt-fetch-and-rank
```

（或者直接说「跑一下本周」。）

一条命令里它做三件事：调抓取脚本把岗位拉下来并粗筛 → 读完整 JD 判断
→ 评级和理由写回笔记。跑完在 Obsidian 里打开 `Dashboards/Home.md`。

产出：vault 里一个岗位一篇笔记 + Weekly Dashboard + 一张从投递到 offer 的 `Tracker.md`，
`[[链接]]` 之间可以直接点。

下面是细节。

## 配置 `config.yaml`：三个必填项

`cp config.example.yaml config.yaml`，然后改下面三处（文件里都标了 `← 改这里`）。
其余的键都有默认值，可以先不管。

### 1. `profiles` —— 你的求职方向

profile 是什么、为什么要分，见
[docs/01 → 先说一个概念](./01-company-database.md#先说一个概念profile)。
模板给了 `profile_a` / `profile_b` 两个占位方向，方向名自己起。

每个方向下面：`id_prefix` 是笔记编号的前缀（不填就取方向名前三个字母），
再加三组词。三组词的作用不一样，别混：

| 键 | 用在哪 | 写成什么样 |
|---|---|---|
| `queries` | **发给招聘网站的搜索词**，同时用来匹配职位名 | 像真实岗位名 |
| `must_have_any` | **硬门槛 + 打分**：一个都没命中的岗位直接丢掉，命中越多分越高 | 你的核心技术词，单个词或短语 |
| `nice_to_have` | 只打分 | 支撑技能，有就加一点分 |

`must_have_any` 既是门槛也是分数，所以它决定了召回率：**写窄了会漏**。
除它之外，粗筛还有两道写死在代码里的门槛：职位名要读起来像科研岗（或 JD 提到
PhD），以及 `phd_required` 打开时 JD 里得有 PhD 信号。

抓取时每条岗位会**对所有 profile 各打一次分，归给分最高的那个**，
所以一个方向的搜索词捞上来的岗位不会被错挂在另一个方向下。

### 2. `sources.ats` —— 从哪抓

填公司的 ATS token，也就是招聘页 URL 里的那段 slug，放在它所用的那家 ATS 下面。
支持 Greenhouse、Lever、Ashby、Workday、SmartRecruiters、BambooHR、iCIMS、
Pinpoint、Rippling、Eightfold——各自的 URL 长什么样，`config.example.yaml`
的注释里列了。

这份名单就是第 01 步的产出——`jobhunt-company-database` 建公司库的时候会顺手
把 token 查出来列给你。

**填错的会被静默跳过**，不报错。所以跑完要看一眼它报告哪个源一条都没返回。
零结果可能是 token 写错，也可能是这家公司当下真的没在招、网络或接口出错、
被限流、或者对方换了 ATS。先打开那家公司的招聘页看一眼，再决定是不是改配置。

ATS 之外还有聚合站（`jobspy`）和 RSS（`rss`）两类源，各自可以单独开关。
用哪些、要不要全开，看你自己。

### 3. `output.vault_path` —— 笔记写到哪

你的 Obsidian vault 的绝对路径。放在哪儿随你。

### 其余可调的

| 键 | 作用 |
|---|---|
| `exclude_academic` | 丢掉大学 / 医院 / 国家实验室的岗位（保留公司和研究所） |
| `allow_industry_postdoc` | 公司里的 postdoc 留着，学术 postdoc 丢掉 |
| `max_years_experience` | JD 要求的年限超过这个数就丢掉，用来过滤过于资深的岗 |
| `exclude_title_terms` | 不想要的**职位名**关键词（intern、manager、sales…），按你的目标层级调。只放层级词，领域词放这里会误杀，原因见下一节 |
| `scoring.min_score` | 低于这个分直接丢掉。嫌抓太多就往上调，嫌漏就往下调 |

---

## 这一步的流程

```
公司库(01)
   │
   ▼                        ┌── /jobhunt-fetch-and-rank ──┐
① 抓取 + 粗筛               │  调 python -m src.main      │
   去各家公司的 ATS、聚合站、 │                             │
   RSS 上，把带你关键词的岗位 │                             │
   全拉下来 → 去重 → 关键词   │                             │
   打分 → 每个岗写成一条笔记  │                             │
   几百条 → 几十条           │                             │
   │                        │                             │
   ▼                        │                             │
② 判断                      │  读完整 JD、评级、写回笔记   │
   跨领域的剔掉 → 三档评级    │                             │
   → 理由写回笔记            └─────────────────────────────┘
   │
   ▼
③ 追踪                      python -m src.setstatus
   投了/面试了就改状态 → 看板和 Tracker 自动刷新
```

**为什么要分成两段**

| 阶段 | 谁来跑 | 成本 |
|---|---|---|
| **① 抓取 + 粗筛** | 纯 Python —— 机械活：发请求、解析、去重、数关键词，不需要判断力 | 免费 |
| **② 判断** | Claude —— 需要读懂上下文 | 订阅内，不用 API key |

分开的原因：关键词**看不出上下文**。一个 JD 里顺带出现的词，会让完全不相关的岗位被归错类。
所以关键词只负责把几百条缩到几十条，**故意放宽、宁可多留**；真正的判断交给读全文。

同样的道理，`exclude_title_terms` 里只放层级词（intern、manager 这种），
**不要放领域否决词**——关键词同样读不出上下文，一个 JD 里顺带提到的领域词
会把不相关的岗位误杀掉。要剔掉跨领域的岗，是第 ② 步读完 JD 的事。

---

## ① 抓取（skill 会替你跑，也可以手动）

```bash
python -m src.main                      # 抓取 + 生成看板
python -m src.main --profile profile_a  # 只抓一个方向
python -m src.main --no-jobspy          # 跳过聚合站,只用 ATS/RSS
python -m src.main --fresh              # 忽略「已看过」缓存
```

Windows 下可以双击 `run_weekly.bat`，也可以用任务计划程序设成每周自动跑
（`setup-schedule.ps1`）。

> **定时任务只跑这一段。** 它调的是 `run_weekly.bat` → `python -m src.main`，
> 也就是抓取、粗筛、生成看板。**读 JD 和评级不会自动发生**——那要你自己
> 在 Claude Code 里说一句 `/jobhunt-fetch-and-rank`。
> 所以定时跑完之后看板上是一批还没评级的岗位，不是已经分好档的。

---

## ② 判断：`jobhunt-fetch-and-rank`

跑之前它会先检查 `config.yaml` 填好了没（profiles 是不是还是占位符、ATS 有没有 token、
vault 路径存不存在），没填好会告诉你而不是硬跑。抓完会报告哪个源一条都没返回——
通常是 token 填错了。

然后对抓到的岗位做两件事：

**相关性判断** —— 读完整 JD，真正跨领域的标 `status: skip`（从看板消失），
profile 分错的顺手改正。

**三档评级** —— `verdict:` = **★★★ Apply** / **★★☆ Maybe** / **★☆☆ Skip**，
同时标注 ghost job 嫌疑、资历不符，**理由必须引用 JD 原句**，写回笔记。

这个 skill 不假设你的领域——它每次都先读 `config.yaml` 的 `profiles` 和你的
master resume，再据此判断。所以换个方向用也不用改 skill。

---

## ③ 追踪：笔记与状态

**一个岗一条笔记**，文件名带编号（前缀是 `config.yaml` 里每个方向的 `id_prefix`，
 比如 `ABC-01`）。frontmatter 里的字段：

| 字段 | 说明 |
|---|---|
| `status` | 投到哪了。三张表都从这里生成，所以只改这里 |
| `profile` | 属于哪个方向 |
| `verdict` | `jobhunt-fetch-and-rank` 给的三档评级 |
| 其余 | 公司、职位、链接、JD 全文 |

状态流转：`new · interested · applied · interview · offer · rejected · skip`

```bash
python -m src.setstatus ABC-08 applied   # 改状态 + 刷新所有看板
python -m src.tracker                    # 只刷新看板(在编辑器里手改状态之后用)
```

---

## 产物：一套互相链接的 Obsidian 文件

![Weekly Dashboard](img/weekly-dashboard.png)

跑完之后 vault 里是这样，所有 `[[链接]]` 在 Obsidian 里可以直接点：

```
JobHunt-Vault/
├─ Dashboards/
│  ├─ Home.md              ← 入口。列出所有 Weekly Dashboard,最新的在最上面
│  ├─ Week-YYYY-MM-DD.md   ← 本周的 Weekly Dashboard
│  └─ Week-...             ← 往周存档,一直留着
├─ Tracker.md              ← Job Tracker。只列投过的
├─ Jobs/
│  └─ Week-YYYY-MM-DD/     ← 每个岗一条笔记,文件名带编号
│     ├─ ABC-01 ….md
│     └─ XYZ-01 ….md
└─ _excluded-log.md        ← 被粗筛丢掉、但可能相关的岗位
```

**三张生成的表，各管一件事**

| 文件 | 是什么 | 看什么 |
|---|---|---|
| **`Dashboards/Home.md`** | 入口 | 每周一行，点进去看那一周 |
| **`Dashboards/Week-*.md`** | Weekly Dashboard | 本周抓到的，按评级排序，隐藏 `skip` |
| **`Tracker.md`** | Job Tracker | **只列投过的**（applied 之后） |

Weekly Dashboard **按 Profile 分区**（分区就是 `config.yaml` 里的 profile 名），每行是：
编号 · Fit 星级 · 状态 · 职位名（`[[链接]]` 到笔记）· 公司 · Apply 外链。

三张表（Home / Weekly Dashboard / Tracker）都是脚本从每条职位笔记自动生成的。如果你直接在表里改东西，下次脚本重新生成时会把你的改动盖掉。所以要改状态，用 `setstatus`（它改的是笔记本身，然后重新生成三张表），而不是去手改表。

**Obsidian 依赖**：只用到原版就有的 wiki 链接和 Properties 面板，
不需要装任何社区插件。用别的 Markdown 编辑器也能看，只是 `[[链接]]` 点不动。

另外每次抓取会生成 `_excluded-log.md`：**本该相关、却被某条规则丢掉的岗位**。
扫一眼可以发现自己的过滤条件是不是太严了。

---

## 一点个人感想

LinkedIn 本身其实挺好用的，界面也很直观。但我用下来觉得有两个问题：筛选条件比较粗糙，岗位推送也不够全面（当然也可能是因为我没花钱）。所以结合上一篇建立的 Company Database，我自己写了一个 Job Tracker。

对我来说，每周打开 Weekly Dashboard，就能看到有哪些新岗位，以及哪些值得花时间仔细研究和申请。而且看着整整齐齐的 Job Tracker，真的很快乐。

---

**上一步**：[01｜Company Database](./01-company-database.md)
**下一步**：[03｜Job Application](./03-job-application.md)
