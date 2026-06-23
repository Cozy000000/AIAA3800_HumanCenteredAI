# 第 11 章：Human-AI Interaction

对应 slide：[lecture_11_human_ai_interaction.pdf](hai_course_slides/lecture_11_human_ai_interaction.pdf)

## 核心问题

Human-AI Interaction 关注人和 AI 如何共同完成任务。好的交互不是让用户无条件信任 AI，而是帮助
用户形成适当信任：知道什么时候该采纳、怀疑、追问、纠正或退出。

## 关键概念

- 先独立判断再看 AI 建议，通常能降低锚定和自动化偏差。
- 解释应服务于决策，不是越多越好。
- 置信度、适用边界和反例比单个推荐更有价值。
- 人类监督只有在有时间、信息、权限和反馈闭环时才真实有效。

## 设计边界

评估 Human-AI Interaction 时，不要只看用户是否喜欢或是否更常采纳 AI。更关键的问题是：

- 团队是否优于最佳单方；
- 人是否能拒绝错误 AI 建议；
- 系统是否在不同用户和场景中造成不同负担；
- 错误是否能被发现、纠正和学习。

## 实践任务

完成 [Lab 6](../labs/06_human_ai_collaboration.ipynb)，比较 AI、人类和团队表现。重点分析自动化偏差、
适当采纳和界面重设计，而不是追求最高总采纳率。

## 讨论题

1. 为什么“human-in-the-loop”不等于人类控制？
2. 解释、置信度和示例分别适合支持什么决策？
3. 当团队不优于最佳单方时，系统是否仍有保留价值？
