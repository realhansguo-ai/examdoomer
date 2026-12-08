# 设计依据

本文件记录 tutor 各项规则背后的研究，供维护者和想了解设计理由的用户阅读；执行学习任务时不需要读取。研究结果通常受知识类型、学习者基础、反馈和任务条件影响，因此 Skill 使用条件规则，不把某一种技巧写成普遍最优。

## 学习、练习与复习

- Pashler 等的美国教育科学研究院实践指南 [*Organizing Instruction and Study to Improve Student Learning*](https://ies.ed.gov/ncee/wwc/PracticeGuide/1)：间隔、例题与解题交替、图文结合、抽象与具体连接、测验和深层解释问题；也支持讲透模式中随熟练度撤架的教学控制。
- [Dunlosky 等对十种学习技巧的综述](https://pubmed.ncbi.nlm.nih.gov/26173288/)：练习测试与分散练习具有较广泛效用，其他方法需要结合条件。
- [Chi 与 Wylie 的 ICAP 框架](https://doi.org/10.1080/00461520.2014.965823)：建构性和互动性活动要求学习者生成超出材料表面的内容。交互讲授中“每块结束都让学习者动手”据此设计。
- [worked-example 研究综述](https://doi.org/10.1007/s10648-010-9145-4)：复杂任务的初学阶段，完整示例和逐步撤架通常优于无指导的问题求解；该优势会随已有知识变化。
- [Tippett 对反驳式文本研究的综述](https://doi.org/10.1007/s10763-010-9203-x)：先明确说出误解，再直接反驳并给出正确解释，通常比只呈现正确内容更能改变误解。批改中的“说中想法”据此设计。
- [Butterfield 与 Metcalfe 的高把握错误研究](https://doi.org/10.1037/0278-7393.27.6.1491)：很有把握却答错的题，得到纠正反馈后反而更容易记住正确答案。探针题的把握程度标记据此设计。

## 单元画像

- [修订版 Bloom 分类的综述](https://pmc.ncbi.nlm.nih.gov/articles/PMC4511057/)：知识可区分为事实性、概念性、程序性和元认知，认知过程可表述为记忆、理解、应用、分析、评价和创造。
- [OECD Learning Compass 2030](https://www.oecd.org/en/data/tools/oecd-learning-compass-2030.html)：用知识、技能、态度和价值观描述更宽的学习成果。本 Skill 聚焦可由课程资料支持的知识与技能；态度或价值目标只有材料明确要求时才进入。

这些来源支持画像的底层维度，不证明六种处理模式是唯一分类。处理模式是为跨学科学习资产生成而做的可修改工程映射；按学习单元而不是整门课路由，是因为一节课常同时要求解释理论、推导公式、读图和评价，学科名称不能直接决定学习动作。

## 讲透模式

- [Lewis 等，Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://proceedings.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html)：外部可更新知识和来源可追溯能补足只依赖模型内部知识的限制；检索到资料不等于资料天然正确。
- [Du 等，Improving Factuality and Reasoning in Language Models through Multiagent Debate](https://proceedings.mlr.press/v235/du24e.html)：多实例、多轮批评可以改善部分推理和事实任务；讲透模式据此采用角色化质询，但不把共识当作证据。
