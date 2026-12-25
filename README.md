<div align="center">

<img src="assets/logo.webp" alt="考试终结者 Exam Terminator" width="520">

# 考试终结者.skill 💀📚

**把课件和往年卷丢进来，还你一份看透老师的备考包。**

[![Agent Skill](https://img.shields.io/badge/Agent_Skill-SKILL.md-ff6a00?style=for-the-badge)](skills/exam-terminator/SKILL.md)
[![Claude Code | Codex](https://img.shields.io/badge/Claude_Code_%7C_Codex-ready-1f2937?style=for-the-badge)](#install)
![状态：测试版](https://img.shields.io/badge/%E7%8A%B6%E6%80%81-%E6%B5%8B%E8%AF%95%E7%89%88-f59e0b?style=for-the-badge)
[![License: MIT](https://img.shields.io/badge/license-MIT-3b82f6?style=for-the-badge)](LICENSE)

</div>

你只说了一句：

> 概率论与数理统计期末 12 月 31 号考，资料都在这个文件夹里，帮我划重点、押题。

它没有反问你一堆问题，直接给你这个 👇

<img src="assets/pack-first-screen.png" alt="备考包第一屏：离考试 6 天，往年大题有 6 道就是作业原题，逐个题位写明今年押什么">

往下翻，是一整套像真卷的押题卷。打印出来没有答案，点一下就能看答案和得分点：

<img src="assets/pack-paper.png" alt="押题卷：仿真卷头，每道题附押题依据和把握">

<sub>截图是 Skill 用一门虚构课程的资料做出来的，[完整样品在这里](examples/README.md)。</sub>

## 备考包里有什么 📦

- 🔍 **出题规律：** 拿往年卷和作业逐题对照，看穿老师的套路，再逐个题位写明今年押什么。没有往年卷，就看老师在课件里反复强调什么
- 🎯 **重点：** 每个 ★★★ 都写明出自哪份材料、会怎么考、照什么步骤拿分。该放弃的也直说
- 📝 **一整套押题卷：** 题型、分值、时长照真卷来，每道题附依据和把握，大题再给一个变式
- 🧾 **原题精讲：** 作业里最像考题、又还没考过的那几道，直接给你讲清楚
- 🃏 **速记：** 名词解释、公式、易混概念，先盖住答案，自己说一遍再点开
- ⏳ **到考前的安排：** 还剩几天就排几天，时间不够就告诉你先放下哪块，最后一晚让你睡觉

一个网页文件，不用联网，手机能看，能打印，能直接发给室友。

## 拿到之后还能干嘛 ✍️

把你写的答案拍照或打字发回去，它按得分点批，用红笔写在备考包里：哪一步开始错的，你脑子里那条错规则是什么，再来一道变式看你改没改过来。

<img src="assets/pack-graded.png" alt="批改后的押题卷：红笔圈出得分，批注写明错在哪一步">

| 你可以说 | 它会做 |
| --- | --- |
| “概率论明天上午 9 点考，我前面基本没听，救命” 🚑 | 不废话，今晚按小时排好，只攻步骤固定的题，每道先看示范再做 |
| “这个没懂，讲一下” | 讲到你能写对一道题为止 |
| “这周考四门，怎么分时间” | 按每小时能多拿几分来分 |
| “老师今天说第 7 章一定考” | 更新重点和押题卷，告诉你改了哪几处 |
| “来一套模拟考” | 出你没做过的题，告诉你分丢在哪 |
| “这是今天的课堂录音” 🎙️ | 整理成笔记，老师说“这个会考”的原话放最前面 |
| “考完了，这是我记得的题” | 对着押题卷算账，押偏了也照实说 |

## 押题靠什么 🎯

靠你们老师自己的材料。可信度从高到低：老师明说的 → 往年卷 → 提纲和范围 → 作业和例题 → 课时和板书。这些都没有，才按同类课程的常见考法猜，而且会标明是猜的。

- 每条依据都写明哪年哪题、第几讲第几页，引用的原话会用脚本回材料里核对
- 只有老师明说会考的才写“必考”
- 不吹押中率。押没押中，都给你备好变式

> [!TIP]
> 想押得准，就把往年卷和复习提纲交出来 🤝

<a id="install"></a>

## 怎么装 🛠️

**Claude Code、Codex 等：**

```bash
npx -y skills add realhansguo-ai/tutor -g --all
```

**能上传 Skill 的网页端或桌面端：** 到 [Releases](https://github.com/realhansguo-ai/tutor/releases) 下载 `exam-terminator.zip`，在 Skill 设置里上传。

装好后新开一个会话，把资料放进文件夹或直接拖进去，说一句“期末 X 号考，帮我准备”。

生成网页版需要 Python 3，只用标准库；没有 Python 也能用，会给你文字版。

## 常见疑问 ❓

<details>
<summary><b>和直接问 AI“帮我划重点”有什么区别？</b></summary>

<br>

好的 AI 直接问也能划出不错的重点。区别在：不用你会提要求，一句话就是全套；每条依据都能查，引用的原话由脚本回材料里核对；做完能接着批，下次从你上次丢分的地方开始，都写在同一份备考包里。

</details>

<details>
<summary><b>什么资料都没有怎么办？</b></summary>

<br>

它会按这门课的常见考法做，并把每一条都标成推测。哪怕只有一页提纲或一张拍糊的往年卷，效果都会好很多。

</details>

<details>
<summary><b>会帮我作弊吗？</b></summary>

<br>

不帮。考试进行中发来的题不答，要你独立完成的作业不代写。往年卷、样卷、押题卷随便刷。

</details>

<details>
<summary><b>哪些考试不适合？</b></summary>

<br>

口语、乐器、体育这类靠长期练习的不适合。概念、理论、计算、论述、案例分析这类课程考试都可以。

</details>

规则背后的研究依据见[这里](skills/exam-terminator/references/research-basis.md)。许可：[MIT](LICENSE)。

> 💀 **为什么叫终结者？** CS 生化模式里，队友一个个倒下，苟到最后的那个化身终结者。考试周就是这么一局。

<div align="center">

如果它帮你多拿了几分，点个 ⭐ 让更多同学看到。押准了还是押偏了，都欢迎提 Issue 吐槽 🙌

</div>
