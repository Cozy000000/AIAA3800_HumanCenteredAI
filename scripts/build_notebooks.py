"""Build the course notebooks from inspectable source cells."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LABS = ROOT / "labs"


def md(text: str):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": text.strip().splitlines(keepends=True),
    }


def code(text: str):
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": text.strip().splitlines(keepends=True),
    }


def notebook(title: str, intro: str, cells: list) -> dict:
    return {
        "cells": [
            md(
                f"""# {title}

{intro}

**提交要求：** 保留执行结果，并完成所有“设计记录”。不要把合成数据结论外推到现实群体。"""
            ),
            *cells,
        ],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.10"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def build() -> dict[str, dict]:
    common = """import numpy as np
import pandas as pd
pd.set_option("display.max_columns", 20)
pd.set_option("display.precision", 3)"""

    lab1 = notebook(
        "Lab 1：课程导论与人类信号系统边界",
        "目标：在建立模型或指标前，先写清 Human-AI 系统观察什么人类信号、推断什么状态、谁会受到影响。",
        [
            md(
                """## 情境

一个假想系统用模型分数决定谁进入下一轮人工审核。这里的数据仍是合成教学数据，但请把它当作
Human-AI 系统边界练习：系统观察到的是代理信号，输出的是推断分数，而不是人的完整能力或价值。"""
            ),
            code(
                common
                + """
from hcai.datasets import make_admissions_data

data = make_admissions_data()
data.head()"""
            ),
            md("## 1. 信号代表性与缺失"),
            code(
                """group_summary = data.groupby(["group", "region"]).agg(
    n=("case_id", "size"),
    qualified_rate=("qualified", "mean"),
    missing_income_rate=("income_proxy", lambda x: x.isna().mean()),
    mean_model_score=("model_score", "mean"),
)
group_summary"""
            ),
            code(
                """overall_missing = data["income_proxy"].isna().mean()
worst_missing = group_summary["missing_income_rate"].max()
print("Overall missing signal:", round(overall_missing, 3))
print("Worst intersection missing signal:", round(worst_missing, 3))
assert worst_missing >= overall_missing"""
            ),
            md(
                """## 2. 写 Human-AI 系统边界

填写：

> 在【情境】中，系统观察【人类信号或代理变量】，推断【状态/能力/风险/建议】；
> 【用户】看到输出并做出【行动】，【受影响者】承担主要错误，纠错路径是【机制】。

然后列出至少一类没有出现在数据中的人或情境。"""
            ),
            md(
                """## 设计记录

1. 这个系统真正观察到的信号是什么？哪些人类状态没有被直接观察？
2. 总体缺失率为什么会掩盖某些人或情境的问题？
3. `qualified` 这样的标签可能混入哪些历史判断或制度偏差？
4. 在补充什么证据之前，你会限制或暂停这个推断？"""
            ),
        ],
    )

    lab2 = notebook(
        "Lab 2：视觉注意、姿态/表情识别中的阈值与差异",
        "目标：用阈值实验理解视觉类 Human-AI 系统中的误报、漏报、群体差异和设计边界。",
        [
            md(
                """## 情境

把 `model_score` 想象成视觉系统对某种状态的置信度，例如注意力不足、动作达标或表情类别。
阈值不是纯数学选择，它决定谁被提醒、谁被忽略、谁被人工复核。"""
            ),
            code(
                common
                + """
from hcai.datasets import make_admissions_data
from hcai.metrics import fairness_report

data = make_admissions_data()
fairness_report(data, truth="qualified", score="model_score", group="group", threshold=0.5)"""
            ),
            md("## 1. 比较多个阈值"),
            code(
                """reports = []
for threshold in [0.35, 0.45, 0.55, 0.65]:
    report = fairness_report(
        data, truth="qualified", score="model_score", group="group", threshold=threshold
    )
    report.insert(0, "threshold", threshold)
    reports.append(report)
tradeoffs = pd.concat(reports, ignore_index=True)
tradeoffs["selected_cases"] = tradeoffs["selection_rate"] * tradeoffs["n"]
tradeoffs"""
            ),
            code(
                """decision_view = tradeoffs.groupby("threshold").agg(
    mean_accuracy=("accuracy", "mean"),
    demographic_parity_gap=("demographic_parity_gap", "first"),
    equalized_odds_gap=("equalized_odds_gap", "first"),
    total_selected_cases=("selected_cases", "sum"),
)
decision_view"""
            ),
            md(
                """## 设计记录

选择一个视觉案例：眼动注意力、姿态动作或表情分类。提出两个合理但冲突的阈值方案：

- 方案 A：优先降低漏报。谁受益，谁承担更多提醒或复核成本？
- 方案 B：优先降低误报。谁可能被漏掉，什么风险被延后发现？

不要只写“选择 gap 最小的阈值”。说明传感条件、误报/漏报成本和人工确认路径。"""
            ),
            code(
                """chosen_threshold = 0.45  # 修改并说明理由
chosen = fairness_report(
    data, truth="qualified", score="model_score", group="group", threshold=chosen_threshold
)
assert chosen["n"].sum() == len(data)
chosen"""
            ),
            md(
                """## 失败模式

即使某阈值使两个 gap 都变小，也不能证明 gaze 等于注意力、姿态等于意图，或表情等于情绪。"""
            ),
        ],
    )

    lab3 = notebook(
        "Lab 3：语音/音频系统中的置信度、拒识与人工复核",
        "目标：设计一个不强迫语音或音频系统回答所有案例的工作流，并检查人工容量与群体影响。",
        [
            code(
                common
                + """
from hcai.datasets import make_admissions_data
from hcai.metrics import expected_calibration_error, selective_prediction_report

data = make_admissions_data()
ece = expected_calibration_error(data["qualified"], data["model_score"])
print("Expected Calibration Error:", round(ece, 3))"""
            ),
            md("## 1. 选择性预测权衡"),
            code(
                """rows = []
for confidence in [0.55, 0.60, 0.70, 0.80, 0.90]:
    report = selective_prediction_report(
        data,
        truth="qualified",
        score="model_score",
        group="group",
        confidence_threshold=confidence,
    )
    report.insert(0, "confidence_threshold", confidence)
    rows.append(report)
selective = pd.concat(rows, ignore_index=True)
selective"""
            ),
            code(
                """capacity = 180
capacity_check = selective.groupby("confidence_threshold").agg(
    total_escalated=("escalated_cases", "sum"),
    worst_group_escalation=("escalation_rate", "max"),
    worst_selective_risk=("selective_risk", "max"),
)
capacity_check["within_capacity"] = capacity_check["total_escalated"] <= capacity
capacity_check"""
            ),
            md(
                """## 设计记录

把 `confidence_threshold` 解释为语音/音频系统的拒识或人工转接边界，并回答：

1. 人工队列容量是否足够？若不足，谁等待更久？
2. 哪个群体更常被拒识？拒识是保护还是服务拒绝？
3. 系统是否提供改说、改写、切换输入方式或人工转接？
4. 哪些严重场景应无条件人工确认，而不依赖置信度？"""
            ),
        ],
    )

    lab4 = notebook(
        "Lab 4：活动与意图推断中的标签、上下文和分歧",
        "目标：用 pairwise preferences 模拟活动/意图标签中的人类分歧，并识别哪些分歧不能压成单一真值。",
        [
            code(
                common
                + """
from hcai.datasets import make_preference_data
from hcai.preferences import fit_bradley_terry

preferences = make_preference_data()
preferences.head()"""
            ),
            md("## 1. 总体模型与群体模型"),
            code(
                """overall = fit_bradley_terry(preferences)
by_group = {
    group: fit_bradley_terry(subset)
    for group, subset in preferences.groupby("annotator_group")
}
utilities = pd.DataFrame({"overall": overall, **by_group})
utilities"""
            ),
            code(
                """rankings = utilities.rank(ascending=False, method="min").astype(int)
rankings"""
            ),
            md(
                """## 2. 重新设计标签协议

当前数据强迫标注者在两项中选择一个。若任务是活动或意图推断，界面应允许：

- 多个活动或意图同时可能；
- 无法从片段判断；
- 缺少关键上下文；
- 行为相同但目标不同；
- 选择理由或所需补充证据。
"""
            ),
            md(
                """## 设计记录

1. 总体排序掩盖了什么活动或意图解释差异？
2. 哪些分歧可能是噪声，哪些是合法情境差异？
3. 若系统只保留多数标签，会对少数场景造成什么影响？
4. 写出一项不应由当前行为数据自动推断的意图。"""
            ),
        ],
    )

    lab5 = notebook(
        "Lab 5：社交互动与心智建模中的多元解释",
        "目标：比较聚合规则，识别平均偏好如何掩盖少数用户边界、社交规范和心智状态差异。",
        [
            code(
                common
                + """
from hcai.preferences import aggregate_group_utilities

group_utilities = pd.DataFrame(
    {
        "majority": [4.5, 2.2, 1.8, 1.0],
        "minority": [-4.0, 1.7, 1.6, 1.2],
    },
    index=["fast_personalization", "user_control", "neutral_default", "no_personalization"],
)
group_utilities"""
            ),
            md("## 1. 比较聚合规则"),
            code(
                """comparison = pd.DataFrame(
    {
        "mean": aggregate_group_utilities(group_utilities, "mean"),
        "maximin": aggregate_group_utilities(group_utilities, "maximin"),
        "majority_weighted": aggregate_group_utilities(
            group_utilities, "weighted", {"majority": 0.85, "minority": 0.15}
        ),
    }
)
comparison"""
            ),
            code(
                """winners = comparison.idxmax()
winners"""
            ),
            md(
                """## 2. 增加边界约束

假设 `fast_personalization` 需要推断敏感属性、心理状态或社交偏好，且没有关闭选项。即使它赢得
多数偏好，也应先判断是否违反隐私、自主性或基本服务约束。写出一个硬约束和一个申诉机制。"""
            ),
            md(
                """## 设计记录

1. 每种规则把社交或心智模型的决定权交给谁？
2. Maximin 保护了谁，又牺牲了什么？
3. 加权是否能修复代表性？谁有权设定权重？
4. 哪些偏好可以个性化，哪些应统一受权利约束？"""
            ),
        ],
    )

    lab6 = notebook(
        "Lab 6：Human-AI Interaction 与适当信任",
        "目标：判断团队是否优于最佳单方，并测量人是否会拒绝错误 AI 建议。",
        [
            code(
                common
                + """
from hcai.datasets import make_collaboration_data
from hcai.metrics import collaboration_report

data = make_collaboration_data()
report = collaboration_report(data)
report"""
            ),
            code(
                """report["best_solo_accuracy"] = report[["ai_accuracy", "human_accuracy"]].max(axis=1)
report["team_gain_over_best_solo"] = report["team_accuracy"] - report["best_solo_accuracy"]
report"""
            ),
            md(
                """## 1. 诊断 automation bias

`adopt_wrong_ai_rate` 衡量 AI 与人意见不同且 AI 错误时，人仍采纳 AI 的比例。
降低这一比例通常比单纯提高总采纳率更有意义。"""
            ),
            code(
                """disagreement = data[data["ai_decision"] != data["human_decision"]].copy()
disagreement["ai_correct"] = disagreement["ai_decision"] == disagreement["truth"]
pd.crosstab(
    [disagreement["group"], disagreement["ai_correct"]],
    disagreement["adopted_ai"],
    normalize="index",
)"""
            ),
            md(
                """## 重新设计

提出一个界面实验，对比：

- 条件 1：先显示 AI 建议；
- 条件 2：人先独立判断，再显示 AI 建议、置信度和适用边界。

主要结果应是恰当采纳和严重错误，而不是主观信任或总采纳率。"""
            ),
            md(
                """## 设计记录

团队是否在每个群体上超过最佳单方？若没有，为什么仍可能保留系统，或为什么应暂停？
人工操作员是否拥有足够时间、信息和权限去推翻 AI？"""
            ),
        ],
    )

    lab7 = notebook(
        "Lab 7：健康场景中的隐私、安全和误用风险",
        "目标：使用完全合成的玩具文本建立健康 Human-AI 系统的防御性检查、风险登记和修复验证。",
        [
            code(
                common
                + """
from hcai.safety import detect_sensitive_patterns, threat_risk_score

toy_logs = [
    "user asked for office hours",
    "contact alice@example.org for a toy demo",
    "password=not-a-real-secret",
    "call 123-456-7890 about the synthetic record",
]
flags = detect_sensitive_patterns(toy_logs)
flags"""
            ),
            code(
                """flags.groupby("category")["flagged"].sum().to_frame("flagged_rows")"""
            ),
            md(
                """检测器只返回类别和行号，不返回匹配内容，以减少日志二次泄漏。真实健康系统中还需要访问
控制、保留期限、误报审核、删除传播和专业确认。正则表达式不能证明数据安全。"""
            ),
            md("## 1. 建立威胁登记"),
            code(
                """threats = pd.DataFrame(
    [
        ["sensitive text retained in logs", "users", 4, 5, 3, 4, "minimize and expire logs"],
        ["over-filter blocks benign support", "dialect users", 3, 3, 2, 2, "appeal and subgroup tests"],
        ["internal access misuse", "users", 2, 5, 4, 4, "least privilege and audit logs"],
    ],
    columns=["threat", "affected_group", "likelihood", "impact", "detectability", "reversibility", "control"],
)
threats["teaching_risk_score"] = threats.apply(
    lambda row: threat_risk_score(
        row["likelihood"], row["impact"], row["detectability"], row["reversibility"]
    ),
    axis=1,
)
threats.sort_values("teaching_risk_score", ascending=False)"""
            ),
            md(
                """## 设计记录

1. 哪些健康或身份数据可以在采集前直接删除？
2. 防护的误报会伤害谁？如何申诉？
3. 哪类事件必须立即暂停系统？
4. 写一个授权范围：允许测试什么，明确禁止什么。

不要把教学检测器用于真实秘密，也不要对真实系统进行未授权测试。"""
            ),
        ],
    )

    lab8 = notebook(
        "Lab 8：Human-AI Coexistence 综合设计评估",
        "目标：把人类信号、AI 推断、交互流程和长期共存风险连接成设计决策。",
        [
            code(
                common
                + """
from hcai.audit import risk_register_summary
from hcai.datasets import make_admissions_data
from hcai.metrics import fairness_report, selective_prediction_report

data = make_admissions_data()
fairness = fairness_report(
    data, truth="qualified", score="model_score", group="group", threshold=0.45
)
selective = selective_prediction_report(
    data,
    truth="qualified",
    score="model_score",
    group="group",
    confidence_threshold=0.70,
)
fairness"""
            ),
            code("selective"),
            md("## 1. 风险登记与行动"),
            code(
                """register = pd.DataFrame(
    [
        ["overconfident human-state inference", "group B", 4, 4, "risk lead", "open", "limit automation; review signal validity"],
        ["manual-review backlog", "all users", 4, 3, "operations", "open", "capacity limit and response-time SLA"],
        ["incorrect proxy signal", "cases with missing data", 3, 4, "data owner", "open", "remove proxy or provide correction"],
        ["no appeal path", "affected users", 5, 5, "program owner", "open", "create independent appeal before pilot"],
    ],
    columns=["risk", "affected_group", "likelihood", "impact", "owner", "status", "mitigation"],
)
prioritized = risk_register_summary(register)
prioritized"""
            ),
            code(
                """deployment_blocked = prioritized["action_required"].any()
print("Deployment blocked by current gate:", deployment_blocked)
assert deployment_blocked"""
            ),
            md(
                """## 2. 竞争方案

比较至少两个方案：

- 继续使用自动推断，但限制场景和置信度；
- 将 AI 输出改为第二意见或用户可编辑建议；
- 放弃某类人类状态推断，只保留低风险反馈。

对每个方案说明受益者、成本承担者、新风险、监控和暂停条件。"""
            ),
            md(
                """## 最终设计结论

用以下格式完成一页结论：

- **决定：** 继续设计 / 限制试点 / 暂停 / 放弃某类推断
- **支持证据：**
- **反对证据与未知项：**
- **上线前必须完成：**
- **暂停触发器与负责人：**
- **用户纠正、退出与申诉：**

当前示例风险登记包含未解决高风险，因此默认结论应为暂停，而不是通过调阈值自动放行。"""
            ),
        ],
    )

    return {
        "01_stakeholder_data_audit.ipynb": lab1,
        "02_fairness_thresholds.ipynb": lab2,
        "03_calibration_abstention.ipynb": lab3,
        "04_preference_modeling.ipynb": lab4,
        "05_pluralistic_aggregation.ipynb": lab5,
        "06_human_ai_collaboration.ipynb": lab6,
        "07_privacy_threat_model.ipynb": lab7,
        "08_end_to_end_audit.ipynb": lab8,
    }


def main() -> None:
    LABS.mkdir(exist_ok=True)
    for filename, contents in build().items():
        path = LABS / filename
        path.write_text(json.dumps(contents, ensure_ascii=False, indent=1) + "\n")
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
