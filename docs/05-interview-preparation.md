# 05｜Interview Preparation
面试准备与可复用知识库建立

**我们的目标是：这家公司面试要用的所有东西集中在一个文件夹里，面试前只打开一个文件夹。**

---

## 怎么用

把 `skills/jobhunt-interview-prep/` 复制到项目的 `.claude/skills/` 下：

```
/jobhunt-interview-prep 准备 <公司> 的面试
```

skill 会做这几件事：

1. **读已有材料。** JD 按这个顺序找：第 02 步的职位笔记（`Jobs/` 里，JD 全文就在里面）
   → 第 03 步直接贴 JD 时存的 `job-description.md` → 都没有才请你贴一份。另外读第 03 步的
   Self-assessment、第 04 步的 Informational Interview 笔记（有就读）。

2. **建公司文件夹，按固定编号放五份文件：**
   - `01-Job-Description` —— 这个岗位的 JD
   - `02-Self-Introduction` —— 自我介绍
   - `03-Bank_Technical` —— 技术题
   - `04-Bank_Behavioral` —— 行为题
   - `05-Company-Specific-Page` —— 这家公司专属的一页（见第 4 条）

   其中 02–04 不是从 Master Templates 整份照搬，而是**复制过来再按这个岗位删减**。

3. **生成 `Study-Materials/` 三份文档**（需要联网查）：
   - `Company-Background` —— 公司做什么、核心技术、融资阶段、和对手比怎么样
   - `Role-and-Key-Reading` —— 这个岗位日常做什么，加 3–10 篇要读的论文
   - `Interviewer` —— 知道面试官是谁时，各自的背景和可能从哪个角度问

4. **最后才生成 `05-Company-Specific-Page`。** 它是整个文件夹里唯一要现写、不能留空的
   一页，必须综合前面所有材料（JD、Self-assessment、Study-Materials）才写得出来，
   所以放在最后一步。

下面是细节。

---

## 两层结构

分两层：**`00-Templates/`** 是通用材料库（Master Templates，所有公司共用，不直接改）；
**`<方向>/<公司> - <职位>/`** 是每收到一个面试邀请就新建的公司文件夹，内容从上面那层
复制过来、按这个岗位删减、再补这家专属的东西。

![Interview Prep 文件夹结构](img/interview-prep.png)

```
Interview Prep/
├─ 00-Templates/              ← Master Templates,通用版本,不直接用
│   Self-introduction · Research-Pitch · Bank_Behavioral · Bank_Technical
│   Company-Specific-Page · Questions-to-Answer · Questions-to-Ask · Interview-Tactics
│
└─ <方向>/<公司> - <职位>/      ← 每收到一个面试邀请就建一个
    ├─ 01-Job-Description.md
    ├─ 02-Self-Introduction.md
    ├─ 03-Bank_Technical.md
    ├─ 04-Bank_Behavioral.md
    ├─ 05-Company-Specific-Page.md   ⭐
    ├─ Study-Materials/              公司背景 · 岗位解读 · 面试官 · 论文
    └─ On-site/                      ← 进到 on-site 阶段才建
```


模板：[`JobHunt-Vault/Interview Prep/00-Templates/`](../JobHunt-Vault/Interview%20Prep/00-Templates/)

**哪份模板去了哪里**

| Master Template | 去哪 | 说明 |
|---|---|---|
| `Self-introduction` | → `02-Self-Introduction.md` | 只改最后一句「为什么这家」 |
| `Bank_Technical` | → `03-Bank_Technical.md` | 只留这个岗位会考的主题——技术题每家不一样，得重新准备 |
| `Bank_Behavioral` | → `04-Bank_Behavioral.md` | 留 2–3 个最合适的故事 |
| `Company-Specific-Page` | → `05-Company-Specific-Page.md` | **生成内容，不是复制空白**，见下一节 |
| `Research-Pitch` | 不复制 | 进到 on-site 要做 Research Presentation 时才用 |
| `Questions-to-Answer` · `Questions-to-Ask` · `Interview-Tactics` | 不复制 | 内化一次就行；反问题库的内容会用在 05 的最后一节 |

---

## Study-Materials：三份标准文档

**`Company-Background.md`** —— 公司做什么、核心科学/技术、什么时候由谁创立、
融资阶段、**和同赛道对手比强弱在哪**。

**`Role-and-Key-Reading.md`** —— 在这个公司背景下这个岗位日常做什么，
加 **3–10 篇最相关的论文（至少一篇综述）**，每篇一句话说明为什么重要。

**`Interviewer.md`** —— 知道面试官是谁的时候：各自的背景、在公司做什么、
和你的交集在哪、可能从什么角度提问。

> **这是整个流程里第一次把比较 general 的公司调研落盘**，生成一份 Obsidian 文档。
> 之后你自己上网做更深入的检索时，可以把查到的东西往这份文档里补——这部分还是得靠你自己。

---

## 05 Company Specific Page

最后一步生成，六节固定顺序：

1. **我对这家公司的了解** —— 面试里这题会先问，所以放第一；保持简短，详细的在 `Study-Materials/` 里
2. **为什么想做这个岗位**
3. **从 JD 反推我会做的项目** —— 外加一句给自己看的判断：
   这个岗位在公司里卡在哪一环
4. **我能带来什么** —— **只写技术能力**
5. **她们可能问我的** —— 连续编号，分主题。
   **gap 那部分直接来自第 03 步的 Self-assessment**
6. **我要问她们的** —— 3–4 个针对这个岗位的

---

## 面试流程（大公司的典型顺序）

```
① HR Phone Screen
② Hiring Manager Interview
③ Team Member Interview（有些公司有）
④ On-site Interview
```

小公司可能跳过 ①，其余大致相同。

**① HR Phone Screen** —— 相对轻松，主要是确认简历背后是个真人，
了解你的背景和求职意向。准备一个简短、口语化的自我介绍，
以及公司在做什么、岗位要求、你为什么对这家和这个岗位感兴趣。

**② / ③ Hiring Manager & 组员** —— 对方先介绍团队和岗位，
然后主要聊科研：你的课题、你会什么、自由发散。中间会夹杂行为题。

**④ On-site** —— 通常从一个 Research Presentation 开始，
然后是和不同部门同事一整天的 1-on-1。这些 1-on-1 本质上有点像**双向的 Informational Interview**——
你在了解对方做什么，对方也在了解你的课题、科研能力，以及你是个什么样的人。

---

## 一点个人感想

具体的 Behavioral Questions 和 Scientific Questions，之后会单独写一篇分享。其实我觉得，会看到这篇帖子、认真思考怎么准备面试的朋友，大概在与人沟通和团队合作方面都不会有太大的问题。

祝大家好运！

---

**上一步**：[04｜Networking](./04-networking.md)
