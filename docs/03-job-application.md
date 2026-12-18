# 03｜Job Application
个性化申请材料准备

决定投一个岗位之后：**先查公司，再改材料。**

---

## 怎么用

把 `skills/jobhunt-tailor/` 复制到项目的 `.claude/skills/` 下。

```
/jobhunt-tailor ABC-08           从看板选中的岗位
/jobhunt-tailor                  然后直接贴 JD（岗位不在 vault 里）
只查一下 <公司>                  停在调研这一步，不往下走
```

它先判断这个岗位属于哪个 profile（读 `config.yaml`，从 JD 全文判断而不是看职位名），
再读对应的 master resume——**那是默认的事实来源**。里面没有的经历、技能、数字
不会被编出来；你也可以在对话里补充真实经历，但要你自己说出来确认。

产出：resume 和 cover letter 的修改建议给在对话里；Self-assessment 写进
`Applications/<公司> - <职位>/match-notes.md`，第 05 步准备面试要用。

下面是细节。

---

## 这一步的流程

```
决定投某个岗位
   │  ① 看板上选中的  或  ② 在别处看到、直接贴 JD
   ▼
                    /jobhunt-tailor
   ┌──────────────────────────────────────────┐
   │ 1. 查公司   联网查证,不写文件             │
   │ 2. Resume 建议  Was → Should be          │
   │ 3. CL 建议   重点是「why this company」   │
   │ 4. Self-assessment → match-notes.md ─────┼──▶ 第 05 步面试准备要用
   └──────────────────────────────────────────┘
   │
   ▼
自己动手改 →（需要的话）让它导出 docx
```

**为什么默认不生成成品**：你要的是知道哪里要改、为什么改，然后自己动手。
我自己更倾向于保留对申请材料的修改控制权。

---

## 基础材料：每个 profile 两份 master

**Master Resume** 是**素材库，不是拿去投的那一份**。尽可能完整地写：
相关的经历、项目、技术技能、成果都放进去，投具体岗位时再从里面挑、删、调顺序。

每个 profile 各一份（profile 是什么见
[docs/01](./01-company-database.md#先说一个概念profile)）。同一段经历在不同份里的
**写法可以完全不同**——强调的点不一样。这就是分 profile 的主要理由。

模板：[`JobHunt-Vault/Templates/Master-Resume-profile_a.md`](../JobHunt-Vault/Templates/Master-Resume-profile_a.md)

放在 vault 的 `Templates/` 下，文件名含 profile 名，例如：

```
Templates/
├─ Master-Resume-<profileA>.md
├─ Master-Resume-<profileB>.md
├─ Master-Cover-Letter-<profileA>.md
└─ Master-Cover-Letter-<profileB>.md
```

**Master Cover Letter** 同理，也是基础版本，不是拿去投的那封。
里面放：六段骨架、每段要回答什么、以及**一封你写得最满意的完整范例**——
投具体岗位时从这里改。

模板：[`JobHunt-Vault/Templates/Master-Cover-Letter-profile_a.md`](../JobHunt-Vault/Templates/Master-Cover-Letter-profile_a.md)

每个 profile 一套。

其中第 ⑤ 段「why this company」是**唯一每家都要重写**的，也是整封信的成败所在。

---

## 先查公司（在对话里，不写文件）

业务、融资阶段、管线、技术栈、最近 12 个月的新闻、面试风格，带来源链接。

这一步查到的东西是**用来支撑下面三个产出的**，不是交付物——
投递阶段还不知道会不会进面试，没必要先建一堆文档。

---

## 三个产出

### 1. Resume 建议

**有一条硬过滤**：一条修改建议必须至少满足以下之一，否则不提——

- 补上了 JD 里有、resume 里没有的关键词
- 去掉了对方不在意的领域包装，换成可迁移的描述
- 补上了你真实做过、但当前漏写、而 JD 要求的事实

**纯换词（意思没变、只是说法不同）一律不输出。**

### 2. Cover Letter 建议

六段逐段说这一封该怎么写，**第 ⑤ 段直接起草**——用调研查到的真实内容。
已经有写好的 cover letter 就同样 Was → Should be，只改需要改的段落。

### 3. Self-assessment → `JobHunt-Vault/Applications/<公司> - <职位>/match-notes.md`

三块：

- **对得上的** —— 引用 JD 的具体要求 + resume 里对应的具体经历
- **Gap** —— JD 要、但你诚实地说没有的，每条给一句怎么接
- **ATS 关键词缺口** —— JD 里的硬关键词，标出 resume 没有的，分成「可以加」和「确实是 gap」

> 这是准备面试时可以重读的信息，从而知道自己缺少的部分。

---

## 一点个人感想

目前我还没有那么信任 AI 可以直接生成一份让我满意的申请材料。所以我更喜欢让它告诉我哪些地方需要改、为什么要改，然后自己手动调整。

另外，Self-assessment 我也会保留下来，收到面试邀请之后可以再拿出来看，尤其是自己存在的那些 gap。

---

**上一步**：[02｜Job Screening & Tracking](./02-job-screening-tracking.md)
**下一步**：[04｜Networking](./04-networking.md)
