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

## 如何使用这套学习指南

这套课程不是“阅读教材 + 运行代码”。推荐按照以下循环学习：

> 阅读概念 → 分析真实系统 → 完成实验 → 做出部署决策 → 反思证据局限

建议选择一个贯穿 12 周的案例，例如 AI 简历筛选、医疗诊断辅助、学生风险预测、
内容审核或生成式 AI 学习助手。每周使用新知识重新审计同一系统，最终材料可以直接发展为
期末项目。

### 每周标准流程

1. **阅读当周章节。** 重点回答：系统影响谁、谁有决定权、哪些价值无法被指标表达、
   系统失败时谁承担代价。
2. **更新案例审计。** 使用当周概念重新检查自己的贯穿案例，不要过早开始优化模型。
3. **完成 Notebook。** 不只运行代码，还要解释结果对应的现实伤害，并提出具体决策。
4. **填写课程模板。** 持续更新 stakeholder map、datasheet、model card 和 risk card。
5. **记录部署判断。** 明确支持证据、反对证据、未知项、负责人和暂停条件。

例如，在公平性实验中，不要只写：

> Group B 的 TPR 更低。

应该写：

> Group B 中真正符合条件的人更容易被模型漏掉。由于模型结果决定能否进入人工审核，
> 这会减少 Group B 获得进一步评估的机会。部署前应暂停自动淘汰，并检查测量误差和
> 申诉机制。

### 建立个人审计日志

建议在自己的学习记录中，每周使用以下结构：

```markdown
# Week 1 Audit Log

## 本周分析系统
例如：AI 简历筛选系统

## 系统决策
谁使用系统，对谁做出什么决策？

## 主要利益相关者
求职者、招聘人员、公司、标注员、监管者……

## 发现的风险
模型错误通过什么路径伤害谁？

## 当前证据与未知项
哪些结论有数据支持？还需要调查什么？

## 当前建议
部署、限制试点、暂停，还是放弃？什么情况必须立即暂停？
```

### 三阶段学习目标

- **第 1–3 周：理解问题。** 完成系统边界、stakeholder map 和 datasheet。能够解释谁受到
  影响、数据代表什么，以及哪些问题不应由现有数据回答。
- **第 4–9 周：分析模型与人机协作。** 完成 Lab 2–6 和中期提案。能够把指标差异解释为
  具体伤害，并设计真实可执行的人工监督。
- **第 10–12 周：安全、治理与最终审计。** 完成 Lab 7–8、risk card、model card 和期末
  项目。能够基于证据选择部署、限制试点、暂停或放弃。

### 第一天如何开始

1. 阅读 [第 1 章：Human-Centered AI 基础](textbook/01_foundations.md)。
2. 选择一个贯穿 12 周的 AI 系统。
3. 填写 [Stakeholder Map](templates/stakeholder_map.md)。
4. 运行 [Lab 1](labs/01_stakeholder_data_audit.ipynb)。
5. 写出第一版部署建议、证据局限和暂停条件。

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
