# 04｜Networking
LinkedIn Outreach 与 Informational Interview

这是整套流程里最依赖你自己出面的一步。准备工作可以由 AI 辅助，真正的交流不能。

---

## 怎么用

把 `skills/jobhunt-info-coldmessage/`、`jobhunt-info-prep/`、`jobhunt-info-thankyou/`
复制到项目的 `.claude/skills/` 下。三个 skill 对应三个动作，按顺序用：

```
/jobhunt-info-coldmessage     贴对方的 LinkedIn profile → 通过 connect 之后发的 DM
/jobhunt-info-prep            约到了,聊之前 → 一页准备笔记
/jobhunt-info-thankyou        聊完了,贴聊天笔记 → 一条简短的 thank-you letter DM
```

产出：cold message 和 thank-you letter 直接给在对话里，复制就能发；
准备笔记写进 vault 的 `Informational Interview/`，聊的时候就在那份文件里记。

下面是细节。

---

## 这一步的流程

```
公司库(01) ──▶ 找这家公司 R&D 的人
                  │
                  ▼
            ① 发 connect 请求
                  │
                  ▼  通过了
            ② 第一条 DM            /jobhunt-info-coldmessage
               通过 connect 的人都发
                  │
                  ▼  对方回了
            ③ 第二条 DM            约一个具体时间
                  │
                  ▼  约到了
            ④ 聊之前准备           /jobhunt-info-prep
               职业路径表 + 针对她背景的问题
                  │
                  ▼
            ⑤ 聊 + 记笔记          直接记在那份文件里
                  │
                  ▼
            ⑥ thank-you letter    /jobhunt-info-thankyou
                  │
                  ▼
            聊到的新公司 → 回流公司库(01)
```

---

## ① 发 connect 请求

从公司库里挑公司，找它 R&D 部门的人，发 connect 请求。**广一点没关系**——
只有一小部分人会通过，而这本身就是在快速筛出可能愿意聊天的人。

### Outreach Tracker

一张自己手填的表，每家公司一行：**Connect** 记发 connect 请求的日期，
**Talked** 记实际聊过几个人。它是**公司级**的记录——用来避免反复去翻同一家公司找人，
不是限制一家只联系一个人（同一个部门里联系几个人是正常的）。

模板：[`JobHunt-Vault/Informational Interview/Outreach-Tracker.md`](../JobHunt-Vault/Informational%20Interview/Outreach-Tracker.md)

---

## ② 第一条 DM

**通过了 connect 的人都发。** 内容是自我介绍 + 为什么找她，
`jobhunt-info-coldmessage` 根据对方的 profile 生成。

模板：[`JobHunt-Vault/Informational Interview/Cold-Message-Template.md`](../JobHunt-Vault/Informational%20Interview/Cold-Message-Template.md)

### 我后来写了个 Chrome extension

这条 DM 要发给很多人，每次都「打开 Claude Code → 贴 profile → 拿到文案 → 回去粘贴」
很烦。我后来的方法是自己写一个 Chrome extension：

- 里面放好模式化的 message
- 接最便宜的那档 GPT 模型 API
- 在 LinkedIn 页面上一键读对方的 profile，按模板生成，然后复制粘贴进聊天框

**这个仓库不提供它**——它和 Claude Code 是分开的两套东西，要自己写。

---

## ③ 第二条 DM：约时间

要是好心人愿意和你聊天，就再发这条，**约一个具体时间**，30 分钟，时间配合对方。

---

## ④ 聊之前：一页准备笔记

`jobhunt-info-prep` 会生成一份文件，包含：

- **对方的职业路径表** —— 年份 / 公司 / 她们做什么 / 角色 / 项目
- **公司简介** —— 2–4 句
- **8–10 个针对这个人的问题**，分三组：行业相关 / 职业发展 / 给我的建议
- **留白的章节**，聊的时候直接往里记

**根据对方的背景准备有针对性的问题。** 先把她的职业路径理一遍——在哪读的书、
怎么进的工业界、换过哪些公司、现在做什么。

> ❌ 「有什么建议吗」「能帮我看看简历吗」
> 　 问题太大，对方要花很多力气才能回。
>
> ✅ 「你从 <A 方向> 转到 <B 方向> 的时候，哪部分经验是最直接能用上的？」
> 　 她看一眼就知道怎么答，而且是在聊她自己。

> **问题的重点在职业、行业和人。** 科学你自己能读，除非是非常相关的点，可以聊；
> 这半小时主要问论文里没有的东西——活是怎么干的、团队怎么运作、她为什么做那几次转变。

模板：[`JobHunt-Vault/Informational Interview/Note-Template.md`](../JobHunt-Vault/Informational%20Interview/Note-Template.md)

---

## ⑤ 聊 + 记笔记

直接记在那份文件的留白处。**Key insights** 三栏，内容自己手填，模板只负责给结构：

- **Career experience**
- **Industry insights**
- **Other takeaways**

**聊到感兴趣的公司，补充回第 01 步的公司库。** 这是公司库里质量最高的来源，
因为是业内人随口说出来的。

---

## ⑥ Thank-You Letter

**隔天或者隔几天发**。一条 LinkedIn DM，**50–90 词，三到五句**。

结构：温暖的开场 → 谢谢时间 → **1–2 件她说过、你很喜欢听到的具体事** →
（可选）一句感谢建议 → 保持联系。

**语气是这一步的关键**：

- 温暖、真诚，不是在走流程
- 具体的东西要以**「我很喜欢听到……」**的方式出现，不是汇报
- **保持简短**

对方如果主动提了下一步（介绍个人、「有需要随时找我」），**在同一条消息里温和地接住**。

---

## 一点个人感想

我对 Informational Interview 的心态其实经历过几个阶段。最开始很紧张，担心不知道说什么。后来有一段时间特别享受，听不同的人讲自己的职业经历，觉得很有意思。再后来，发现自己问的问题越来越重复，听到的答案也越来越相似，甚至一度变得有点功利，想着多认识一个人、多一个 connection、多一个 referral 的机会。

现在觉得，比较重要的还是自己到底想从这半个小时里了解什么。当然，我也不是一开始就知道什么样的问题值得问，这个也是慢慢摸索出来的。之后有机会可以单独写一篇，分享一些我自己比较喜欢问的问题。

---

**上一步**：[03｜Job Application](./03-job-application.md)
**下一步**：[05｜Interview Preparation](./05-interview-preparation.md)
