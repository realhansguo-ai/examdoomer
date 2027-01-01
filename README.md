<div align="center">

<img src="assets/logo.webp" alt="考试终结者 Exam Terminator" width="520">

# 考试终结者.skill 💀📚

**每场考试都有出题人，出题人都有习惯。**

装进你的 AI agent，它就是一位看透你们老师的备考教练。<br>
逆向出题、批改、讲题、排计划，你只管说话。

[![Agent Skill](https://img.shields.io/badge/Agent_Skill-SKILL.md-ff6a00?style=for-the-badge)](skills/exam-terminator/SKILL.md)
[![Claude Code | Codex](https://img.shields.io/badge/Claude_Code_%7C_Codex-ready-1f2937?style=for-the-badge)](#install)
[![License: MIT](https://img.shields.io/badge/license-MIT-3b82f6?style=for-the-badge)](LICENSE)

[**怎么装**](#install) · [**看完整对话**](examples/微观经济学/对话.md) · [**怎么逆向**](#evidence) · [**学习方法**](#method) · [**常见疑问**](#faq) · [**English**](#english)

</div>

### 别人从第一章开始复习，你从考卷往回推。

它不是出卷网站，也不用你学新软件。它是一个 Skill，装进 Claude Code、Codex 这类 agent，以后备考就是说话：

<img src="assets/demo.gif" alt="演示：在 agent 里说一句话，它读完文件夹，逆向老师的出题方式并交出备考包；学生发来作答，它说中错在哪；第二天接着聊，它拿昨天的错和今天的答案对比；时间不够时，它改当晚的计划">

<sub>课程和学生的话是虚构的，它的回复节选自一次真实运行，等待时间已略去。[完整对话](examples/微观经济学/对话.md) · [它交出的备考包](examples/README.md)</sub>

放在 agent 里用，比复制粘贴问 AI 多了三样：

- **自己读资料。** 往年卷、作业、课件放进文件夹就行，不用一份份上传、一段段粘贴
- **记得你。** 哪天错在哪、当时怎么想的，都记在文件里。隔天新开会话说一句“继续”，它就接着来
- **改在同一份里。** 批改、错题、新划的范围都写回你的备考包，越用越贴合你

**适合你，如果：** 考的是大学课程的期中期末，手上有往年卷、提纲、作业、课件里的任意一样。往年卷加作业最准。<br>
**不适合：** 口语、乐器、体育这类靠长期练的考试，或者想要一个“保过”的承诺。

## 考试周随便使唤 🗣️

| 你说 | 它做 |
| --- | --- |
| “期末 31 号考，资料都在文件夹里” | 不反问，直接逆向出题方式，交出备考包 |
| “写完了，你看看” | 按得分点给分，说中你是怎么想错的，再出一道变式 |
| “继续” | 从你昨天错的地方接着来 |
| “这个没懂，讲一下” | 讲到你能写对一道题为止 |
| “今晚只剩一个小时了” | 砍掉次要的，只留最值分的，后面几天跟着重排 |
| “这周考四门，怎么分时间” | 按每小时能多拿几分来分 |
| “老师今天说第 7 章一定考” | 更新重点和押题卷，告诉你改了哪几处 |
| “这是今天的课堂录音” 🎙️ | 整理成笔记，老师说“这个会考”的原话放最前面 |
| “来一套模拟考” | 出你没做过的题，告诉你分丢在哪 |
| “明天上午 9 点考，我基本没听，救命” 🚑 | 今晚按小时排好，只攻步骤固定的题，每道先看示范再做 |
| “考完了，这是我记得的题” | 对着押题卷算账，押偏了也照实说 |

<a id="install"></a>

## 怎么装 🛠️

把这句话发给你的 AI（Claude Code、Codex 等能装 Skill 的都行）：

```text
帮我安装这个 Skill，装好后告诉我怎么用：https://github.com/realhansguo-ai/examdoomer
```

装好后新开一个会话，把资料放进文件夹，说一句“期末 X 号考，帮我准备”。

<details>
<summary><b>想自己装，或者用的是网页端</b></summary>

<br>

**一行命令**（需要 Node.js）：

```bash
npx -y skills add realhansguo-ai/examdoomer -g --all
```

**手动装到 Claude Code：**

```bash
git clone https://github.com/realhansguo-ai/examdoomer.git
mkdir -p ~/.claude/skills
cp -R examdoomer/skills/exam-terminator ~/.claude/skills/
```

**能上传 Skill 的网页端或桌面端：** 点本页右上方的 **Code → Download ZIP**，解压后把 `skills/exam-terminator` 这个文件夹单独压缩成 zip，再到 Skill 设置里上传。

生成网页版需要 Python 3，不用装别的库。没有 Python 也能用，会给你文字版。

</details>

## 它知道你是怎么想错的 ✍️

拍照或打字发过去都行。下面是实际运行的一段，学生求需求函数时，把旧价格下算出的 Y=0.4X 直接代了进去：

> **学生：** Y=0.4X 代进去，Px·X+2X=150，X=150/(Px+2)。弹性就是求导……
>
> **考试终结者：** 这个 0.4 是用 Px=4 算出来的，Px 一变它就不成立。你的式子在 Px=4 时也得 25，所以看起来没问题。换成 Px=2 就露馅了：真正的最优购买量是 50，你的式子算出来是 37.5。

讲完当场补一道变式。第二天开一个全新的会话，只说“继续”，它拿出昨天那道题。学生做对后，它把两天的话摆在一起：

| 昨天你写的 | 今天你写的 |
| --- | --- |
| “Y=0.4X 代进去” | “Px 会变，所以先留着字母” |
| “弹性就是求导” | “还要乘 P/X” |

[看完整对话](examples/微观经济学/对话.md)，从考前 7 天到考前 4 天，跨三个会话，回复没有改过字。

<a id="evidence"></a>

## 怎么逆向一场考试 🧬

和拆一台机器一样，从成品往回推：

| 步骤 | 实际在做什么 |
| --- | --- |
| **1. 拆解** | 把往年卷拆成题位、分值、考法 |
| **2. 比对** | 逐题对照作业和提纲，找出原题和改动 |
| **3. 还原** | 写出老师的出题习惯，每条带凭据 |
| **4. 重建** | 照这套习惯，出一整套今年的押题卷 |
| **5. 验证** | 考完告诉它考了什么，押偏了也照实说 |

前三步的结果，就是备考包第一屏的**逆向报告**，截图就能发班群：

<img src="assets/pack-first-screen.png" alt="逆向报告：两年 10 道大题有 6 道是作业题，两次多加一问，第四题前两问一字不差，第五题要换题，还剩 7 道作业题没考过">

全程不靠玄学，只用你手上已有的课程资料：

**老师明说的 → 往年卷 → 提纲和范围 → 作业和例题 → 课时和板书**

越靠前越可信。这些都没有，才按同类课程的常见考法猜，并且标明是猜的。

- **每道题都写依据。** 哪年第几题、第几讲第几页，你可以自己翻回去查
- **引用的原话由脚本核对。** 材料里找不到这句，网页就不会生成
- **不乱喊“必考”。** 只有老师或考纲明说会考才这么写
- **不吹押中率。** 所以大题都给你备了变式，换个问法也不慌

> [!TIP]
> 想押得准，就把往年卷和复习提纲交出来 🤝

## 它交给你的备考包 📦

聊天记录会被刷走，所以结果都落在一个网页文件里：不用联网，电脑手机都能看，发给室友也能直接打开。

| | 里面有 |
| --- | --- |
| 🧬 **逆向报告** | 老师的出题习惯，三到五条，每条都写明凭据 |
| 🔍 **出题规律** | 往年卷和作业逐题对照，每个题位写明今年押什么。没有往年卷，就看老师在课件里反复强调什么 |
| 🎯 **重点** | 每个 ★★★ 都写清出自哪份材料、会怎么考、照什么步骤拿分。该放弃的也直说 |
| 📝 **一整套押题卷** | 题型、分值、时长照着往年卷出。每道题附依据和把握，大题再送一个变式 |
| 🧾 **原题精讲** | 作业里最像考题、又还没考过的那几道，完整解答 |
| 🃏 **速记** | 名词解释、公式、易混概念。先盖住答案，自己说一遍再点开 |
| ⏳ **复习安排** | 剩几天排几天。时间不够就告诉你先扔哪块，最后一晚让你睡觉 |

<img src="assets/pack-phone.png" alt="手机宽度下的备考包：第一屏、押题卷和点开才显示答案的速记">

<details>
<summary><b>看打印出来的卷子，和批改以后的样子</b></summary>

<br>

直接打印，就是一张有卷头、有密封线、没有答案的卷子：

<img src="assets/pack-paper.png" alt="押题卷：仿真卷头，每道题附押题依据和把握">

批改后，分数和批注写回同一份：

<img src="assets/pack-graded.png" alt="批改后的押题卷：红笔圈出得分，批注写明错在哪一步">

</details>

<a id="method"></a>

## 不只押题，是真的让你学会 🧠

押题帮你选对该学什么，学会靠方法。这些不用你懂，它带着你做：

| 方法 | 用在哪 |
| --- | --- |
| 🗣️ **费曼学习法** | 最重要的考点，做对题以后，再让你用大白话讲给“没上过这门课的室友”听。哪里绕过去了，就只补哪里 |
| 🧩 **主动回忆** | 速记先盖住答案，复习先出题，不让你对着笔记点头 |
| 📅 **间隔重复** | 隔 1、2、4、8 天再考你一次，离考试越近，间隔越短 |
| 🪜 **示范逐步撤掉** | 先看完整示范，再补缺了几步的，最后自己写 |
| 🔀 **变式和混合练习** | 换条件、换背景，容易混的考点放在一起考，只背答案过不了关 |
| 🎯 **纠正错误想法** | 不只贴正确答案，先说中你用错的那条规则 |

想看出处，[这些方法背后的研究在这里](skills/exam-terminator/references/research-basis.md)。

<a id="faq"></a>

## 常见疑问 ❓

<details>
<summary><b>和直接问 AI“帮我划重点”有什么区别？</b></summary>

<br>

好的 AI 直接问也能划出不错的重点。区别有三个：

- **不用你会提要求。** 一句话就是全套，不用自己想还缺什么
- **依据能查。** 写明出处，引用的原话由脚本回材料里核对
- **做完能接着聊。** 批改、错题和后面的安排都写在同一份备考包里，下次从你丢分的地方开始

</details>

<details>
<summary><b>什么资料都没有怎么办？</b></summary>

<br>

它会按这门课的常见考法做，并把每一条都标成推测。哪怕只有一页提纲或一张拍糊的往年卷，效果都会好很多。

</details>

<details>
<summary><b>哪些考试适合？</b></summary>

<br>

大学课程的期中期末，概念、理论、计算、论述、案例分析都可以。只要有资料能对照，文科理科都行。

逆向这套方法可以推广到别的考试，但目前只为课程考试打磨过。

</details>

<details>
<summary><b>会帮我作弊吗？</b></summary>

<br>

不帮。考试进行中发来的题不答，要你独立完成的作业不代写。往年卷、样卷、押题卷随便刷。

</details>

## 为什么叫终结者 💀

CS 生化模式里，队友一个个倒下，苟到最后的那个化身终结者。考试周就是这么一局。

## 帮个小忙 ⭐

<div align="center">

**直接拉走用也行，但如果它帮你多拿了几分，回来点个 ⭐**

免费开源，没有广告。star 越多，下一个考前崩溃的同学越容易刷到它。

[**⭐ 去点 star**](https://github.com/realhansguo-ai/examdoomer)

</div>

**考完了？来[晒押题结果](https://github.com/realhansguo-ai/examdoomer/issues/new?template=exam-result.yml)** 🎯 押中几道、押偏几道都欢迎，偏了的对改进最有用。遇到问题或想加功能，[提个 issue](https://github.com/realhansguo-ai/examdoomer/issues/new/choose)。

考试周别一个人扛，复制这段发到班群 👇

```text
考试终结者.skill：装进 Claude Code、Codex 就是备考教练。逆向老师怎么出题，能批改、能讲题、记得你错在哪。
免费开源：https://github.com/realhansguo-ai/examdoomer
```

<a id="english"></a>

<details>
<summary><b>English summary</b></summary>

<br>

**Exam Terminator** is a skill you install in an AI agent such as Claude Code or Codex. You talk to it all through exam week: it reads your course folder (past papers, outlines, homework, slides), grades your answers, explains what you got wrong, remembers it the next day, and re-plans when time runs short. Its first reply is a single offline HTML exam pack: a reverse-engineered report on how your instructor sets questions, a full predicted paper with a cited reason for every question, worked solutions, flashcards, and a day-by-day plan.

Questions follow the language of your exam, and explanations follow the language you write in. The pack's built-in labels and this documentation are in Chinese for now.

```bash
npx -y skills add realhansguo-ai/examdoomer -g --all
```

Then open a new session in the folder with your materials and say: "My final is on May 12, help me prepare."

</details>

<div align="center">

[更新记录](CHANGELOG.md) · [MIT License](LICENSE)

</div>
