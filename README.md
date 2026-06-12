# AIAA3800 Human-Centered AI

一套面向高年级本科生的 12 周中文自学教材。课程把 Human-Centered AI
视为一个社会技术系统问题：不仅问“模型准不准”，还问“谁定义目标、谁承担错误、
人类何时能够理解、干预和退出”。

## 学完后你应该能够

- 识别 AI 系统的直接用户、间接利益相关者、权力关系与潜在伤害。
- 审计数据代表性、公平性、校准、隐私与人类监督机制。
- 设计并评估人机协作工作流，而不是只比较模型准确率。
- 从人类偏好数据拟合简单模型，并识别偏好聚合中的价值冲突。
- 为 AI 系统编写 risk card、model card、监控方案与事故响应流程。

## 学习路线

| 周 | 主题 | 教材 | 实践 |
|---|---|---|---|
| 1 | Human-Centered AI 基础 | [第 1 章](textbook/01_foundations.md) | [Lab 1](labs/01_stakeholder_data_audit.ipynb) |
| 2 | 价值敏感与参与式设计 | [第 2 章](textbook/02_value_sensitive_design.md) | Lab 1 |
| 3 | 数据来源、同意与代表性 | [第 3 章](textbook/03_data_consent_representation.md) | Lab 1 |
| 4 | 公平性与算法伤害 | [第 4 章](textbook/04_fairness_harms.md) | [Lab 2](labs/02_fairness_thresholds.ipynb) |
| 5 | 可解释性、信任与不确定性 | [第 5 章](textbook/05_explainability_trust_uncertainty.md) | [Lab 3](labs/03_calibration_abstention.ipynb) |
| 6 | 从人类反馈中学习 | [第 6 章](textbook/06_learning_from_feedback.md) | [Lab 4](labs/04_preference_modeling.ipynb) |
| 7 | Pluralistic Alignment | [第 7 章](textbook/07_pluralistic_alignment.md) | [Lab 5](labs/05_pluralistic_aggregation.ipynb) |
| 8 | Human-AI Interaction | [第 8 章](textbook/08_human_ai_interaction.md) | [Lab 6](labs/06_human_ai_collaboration.ipynb) |
| 9 | 以人为中心的评估 | [第 9 章](textbook/09_human_centered_evaluation.md) | Lab 6 |
| 10 | 隐私、安全与红队 | [第 10 章](textbook/10_privacy_safety_red_teaming.md) | [Lab 7](labs/07_privacy_threat_model.ipynb) |
| 11 | 部署治理与持续监督 | [第 11 章](textbook/11_governance_monitoring.md) | [Lab 8](labs/08_end_to_end_audit.ipynb) |
| 12 | 系统审计与重新设计 | [第 12 章](textbook/12_audit_redesign.md) | Lab 8 + 期末项目 |

逐周节奏与验收门槛见 [syllabus.md](syllabus.md)，课程考核与项目要求见
[assignments/README.md](assignments/README.md)，外部课程与论文来源见
[references/sources.md](references/sources.md)。

## 环境

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/generate_data.py
pytest
python scripts/check_notebooks.py
```

核心实验只需要 CPU。`matplotlib` 与 `seaborn` 用于扩展绘图；没有它们时 notebook
仍可完成主要任务。所有核心数据均为合成数据，不使用真实个人敏感信息。

## 实践原则

1. **先写使用情境，再算指标。** 同一个数值在不同决策权和错误成本下含义不同。
2. **报告分布而非只报平均值。** 至少检查群体、交叉群体和最差群体。
3. **把拒答与人工升级当作产品能力。** 模型不应被迫回答所有问题。
4. **明确不可解决的价值冲突。** 技术指标不能替代政治和组织决策。
5. **每个改进都要写失败模式。** “更公平”“更透明”不是无条件成立的结论。

## 目录

- `textbook/`：12 周教材正文。
- `labs/`：8 个可执行 notebook。
- `hcai/`：实验共用指标、数据与偏好建模工具。
- `data/`：确定性生成的小型合成数据。
- `assignments/`：作业、期末项目与评分标准。
- `templates/`：审计和治理模板。
- `tests/`：工具函数测试。
