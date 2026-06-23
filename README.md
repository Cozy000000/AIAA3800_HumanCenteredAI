# AIAA3800 Human-Centered AI

这是一套围绕真实课程 slide 编排的 12 周中文学习材料。课程从“人”出发：
先理解人的感知、身体、语音、活动、意图、社交、健康与心智，再讨论 AI 系统如何感知、
推断、协作，并在真实使用情境中与人共存。

本仓库中的 PDF slide 位于
[textbook/hai_course_slides](textbook/hai_course_slides)。Markdown 讲义、实验和作业用于
帮助自学者把 slide 内容转化为分析、设计和评估任务。

## 学完后你应该能够

- 解释常见人类信号：眼动、姿态、手势、表情、语音、活动、意图、社交行为和健康状态。
- 判断 AI 系统从人类信号推断人类状态时，哪些结论有证据支持，哪些只是过度推断。
- 设计 Human-AI 交互流程，使人有足够的信息、时间和权限理解、纠正或拒绝系统建议。
- 分析人类数据采集中的代表性、隐私、标签歧义、情境缺失和误用风险。
- 为一个 Human-AI 系统提出可验证的评估方案和设计改进。

## 学习路线

| 周 | 主题 | 讲义 | Slide | 实践 |
|---|---|---|---|---|
| 1 | Course Overview and Introduction | [第 1 章](textbook/01_course_overview_and_introduction.md) | [lecture 1](textbook/hai_course_slides/lecture_1_course_overview_and_introduction.pdf) | [Lab 1](labs/01_stakeholder_data_audit.ipynb) |
| 2 | Human Eye Movement and Visual Attention | [第 2 章](textbook/02_human_eye_movement_and_visual_attention.md) | [lecture 2](textbook/hai_course_slides/lecture_2_human_eye_movement_and_visual_attention.pdf) | [Lab 2](labs/02_fairness_thresholds.ipynb) |
| 3 | Human Body Pose and Hand Gesture | [第 3 章](textbook/03_human_body_pose_and_hand_gesture.md) | [lecture 3](textbook/hai_course_slides/lecture_3_human_body_pose_and_hand_gesture.pdf) | Lab 2 |
| 4 | Human Face and Emotion | [第 4 章](textbook/04_human_face_and_emotion.md) | [lecture 4](textbook/hai_course_slides/lecture_4_human_face_and_emotion.pdf) | Lab 2 |
| 5 | Human Speech and Audio | [第 5 章](textbook/05_human_speech_and_audio.md) | [lecture 5](textbook/hai_course_slides/lecture_5_human_speech_and_audio.pdf) | [Lab 3](labs/03_calibration_abstention.ipynb) |
| 6 | Human Activity | [第 6 章](textbook/06_human_activity.md) | [lecture 6](textbook/hai_course_slides/lecture_6_human_activity.pdf) | [Lab 4](labs/04_preference_modeling.ipynb) |
| 7 | Human Intention | [第 7 章](textbook/07_human_intention.md) | [lecture 7](textbook/hai_course_slides/lecture_7_human_intention.pdf) | Lab 4 |
| 8 | Human Social Interaction | [第 8 章](textbook/08_human_social_interaction.md) | [lecture 8](textbook/hai_course_slides/lecture_8_human_social_interaction.pdf) | [Lab 5](labs/05_pluralistic_aggregation.ipynb) |
| 9 | Human Health | [第 9 章](textbook/09_human_health.md) | [lecture 9](textbook/hai_course_slides/lecture_9_human_health.pdf) | [Lab 7](labs/07_privacy_threat_model.ipynb) |
| 10 | Human Mind | [第 10 章](textbook/10_human_mind.md) | [lecture 10](textbook/hai_course_slides/lecture_10_human_mind.pdf) | Lab 5 |
| 11 | Human-AI Interaction | [第 11 章](textbook/11_human_ai_interaction.md) | [lecture 11](textbook/hai_course_slides/lecture_11_human_ai_interaction.pdf) | [Lab 6](labs/06_human_ai_collaboration.ipynb) |
| 12 | Human-AI Coexistence | [第 12 章](textbook/12_human_ai_coexistence.md) | [lecture 12](textbook/hai_course_slides/lecture_12_human_ai_coexistence.pdf) | [Lab 8](labs/08_end_to_end_audit.ipynb) |

逐周节奏与验收门槛见 [syllabus.md](syllabus.md)。课程考核与项目要求见
[assignments/README.md](assignments/README.md)。

## 如何使用这套学习指南

推荐按照以下循环学习：

> 阅读 slide → 理解人类信号 → 分析 AI 推断 → 完成实验 → 写出设计或评估决策

每周选择一个贯穿案例，例如注意力感知学习系统、姿态识别健身应用、语音助手、活动识别看护
系统、驾驶员意图预测、社交机器人、健康监测或 AI 辅助决策界面。每周用新主题重新检查同一
系统，最终发展为期末项目。

### 每周标准流程

1. **阅读当周 slide 与讲义。** 先写清人类信号是什么、如何被观察、什么不能被直接推断。
2. **更新案例分析。** 说明系统采集什么数据、预测什么状态、在什么情境中使用。
3. **完成 notebook。** 不只运行代码，还要解释阈值、置信度、标签和人类分歧对应的设计后果。
4. **记录风险边界。** 写出代表性、隐私、误识别、过度信任和误用风险。
5. **给出评估决策。** 明确支持证据、反对证据、未知项和下一步验证。

### 建立个人设计日志

建议每周使用以下结构：

```markdown
# Week 1 Design Log

## 本周 Human-AI 系统
例如：课堂注意力感知系统

## 人类信号
系统观察哪些行为或生理信号？这些信号能说明什么，不能说明什么？

## AI 推断
模型输出什么状态、分数或建议？它依赖哪些标签和情境假设？

## 交互与责任
谁看到结果？谁可以纠正、关闭、申诉或改变系统行为？

## 当前证据与未知项
哪些结论有数据支持？还缺少什么用户研究或场景测试？

## 当前设计建议
继续设计、限制使用、增加人工复核、暂停，还是放弃某个推断目标？
```

## 环境

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/generate_data.py
pytest
python scripts/check_notebooks.py
```

核心实验只需要 CPU。所有课堂数据均为合成数据，不对应真实个人、机构或人口群体。

## 目录

- `textbook/`：12 周中文讲义和真实课程 slide。
- `labs/`：8 个可执行 notebook。
- `hcai/`：实验共用指标、数据与偏好建模工具。
- `data/`：确定性生成的小型合成数据。
- `assignments/`：讨论题、中期提案、期末项目与评分标准。
- `templates/`：系统分析与风险记录模板。
- `tests/`：工具函数测试。
