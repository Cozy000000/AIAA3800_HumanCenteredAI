"""Build the course notebooks from inspectable source cells."""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf


ROOT = Path(__file__).resolve().parents[1]
LABS = ROOT / "labs"


def md(text: str):
    return nbf.v4.new_markdown_cell(text.strip())


def code(text: str):
    return nbf.v4.new_code_cell(text.strip())


def notebook(title: str, intro: str, cells: list) -> nbf.NotebookNode:
    return nbf.v4.new_notebook(
        cells=[
            md(
                f"""# {title}

{intro}

**提交要求：** 保留执行结果，并完成所有“决策记录”。不要把合成数据结论外推到现实群体。"""
            ),
            *cells,
        ],
        metadata={
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.10"},
        },
    )


def build() -> dict[str, nbf.NotebookNode]:
    common = """import numpy as np
import pandas as pd
pd.set_option("display.max_columns", 20)
pd.set_option("display.precision", 3)"""

    lab1 = notebook(
        "Lab 1：利益相关者与数据审计",
        "目标：在计算模型性能前，先检查系统边界、代表性、缺失模式和无法由数据回答的问题。",
        [
            md(
                """## 情境

一个假想机构用模型分数决定谁进入下一轮人工审核。`qualified` 是教学用结果标签，
不是客观的人类价值。Group A/B 不代表现实人口群体。"""
            ),
            code(
                common
                + """
from hcai.datasets import make_admissions_data

data = make_admissions_data()
data.head()"""
            ),
            md("## 1. 代表性与缺失"),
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
print("Overall missing income:", round(overall_missing, 3))
print("Worst intersection missing income:", round(worst_missing, 3))
assert worst_missing >= overall_missing"""
            ),
            md(
                """## 2. 写系统边界

填写：

> 在【情境】中，【决策者】使用系统对【受影响者】做出【决策】；系统优化【指标】，
> 主要错误由【承担者】承受，纠错渠道是【机制】。

然后列出至少一类没有出现在数据中的间接受影响者。"""
            ),
            md(
                """## 决策记录

1. 总体缺失率为什么会掩盖问题？
2. `qualified` 可能包含哪些历史制度判断？
3. 哪项决策不能仅根据此数据作出？
4. 在补充什么证据之前，你会暂停部署？"""
            ),
        ],
    )

    lab2 = notebook(
        "Lab 2：公平性指标与阈值权衡",
        "目标：比较阈值下的群体错误分布，并将指标冲突翻译成真实成本。",
        [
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
                """## 决策记录

提出两个合理但冲突的方案：

- 方案 A：优先降低漏判。谁受益，谁承担人工审核成本？
- 方案 B：优先限制误判或资源总量。谁会失去机会？

不要仅写“选择 gap 最小的阈值”。说明制度目标、错误成本、申诉和人工复核能力。"""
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

即使某阈值使两个公平 gap 都变小，也不能证明任务正当、数据有效或流程具有程序正义。"""
            ),
        ],
    )

    lab3 = notebook(
        "Lab 3：校准、拒答与人工升级",
        "目标：设计一个不强迫模型回答所有案例的工作流，并检查人工容量与群体影响。",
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
                """## 决策记录

选择一个拒答阈值，并回答：

1. 人工队列容量是否足够？若不足，等待期间谁受损？
2. 哪个群体更常被拒答？拒答是保护还是服务拒绝？
3. 人工审核是否有证据比模型可靠？
4. 哪种严重错误应无条件升级，而不依赖置信度？"""
            ),
        ],
    )

    lab4 = notebook(
        "Lab 4：人类偏好与 Bradley-Terry 模型",
        "目标：从 pairwise preferences 拟合可检查的效用模型，并识别合法群体分歧。",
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
                """## 2. 检查标注协议

当前数据强迫标注者在两项中选择一个。重新设计界面，使其允许：

- 两者都不可接受；
- 无明显偏好；
- 缺少上下文，无法判断；
- 选择理由或受影响价值。
"""
            ),
            md(
                """## 决策记录

1. 总体排序掩盖了什么？
2. 哪些分歧可能是噪声，哪些可能是合法价值冲突？
3. 若部署团队只选择人数更多的标注群体，会发生什么？
4. 写出一项不应通过偏好最大化解决的安全约束。"""
            ),
        ],
    )

    lab5 = notebook(
        "Lab 5：多元偏好聚合与少数意见保护",
        "目标：比较社会选择规则，识别平均效用如何掩盖严重少数群体伤害。",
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
                """## 2. 增加权利约束

假设 `fast_personalization` 需要推断敏感属性且没有关闭选项。即使它赢得多数偏好，也应先
判断是否违反隐私、非歧视或基本服务约束。写出一个硬约束和一个申诉机制。"""
            ),
            md(
                """## 决策记录

1. 每种规则把决定权交给谁？
2. Maximin 保护了谁，又牺牲了什么？
3. 加权是否能修复代表性？谁有权设定权重？
4. 哪些选择应提供个性化，哪些应统一受权利约束？"""
            ),
        ],
    )

    lab6 = notebook(
        "Lab 6：Human-AI 协作与适当信任",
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
- 条件 2：人先独立判断，再显示 AI 建议和适用边界。

主要结果应是恰当采纳和严重错误，而不是主观信任或总采纳率。"""
            ),
            md(
                """## 决策记录

团队是否在每个群体上超过最佳单方？若没有，为什么仍可能保留系统，或为什么应暂停？
人工操作员是否拥有足够时间、信息和权限去推翻 AI？"""
            ),
        ],
    )

    lab7 = notebook(
        "Lab 7：隐私威胁建模与安全红队",
        "目标：使用完全合成的玩具文本建立防御性检查、风险登记和修复验证。",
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
                """检测器只返回类别和行号，不返回匹配内容，以减少日志二次泄漏。真实系统中还需要访问控制、
保留期限、误报审核和删除传播。正则表达式不能证明数据安全。"""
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
                """## 决策记录

1. 哪些数据可以在采集前直接删除？
2. 防护的误报会伤害谁？如何申诉？
3. 哪类事件必须立即暂停系统？
4. 写一个授权范围：允许测试什么，明确禁止什么。

不要把教学检测器用于真实秘密，也不要对真实系统进行未授权测试。"""
            ),
        ],
    )

    lab8 = notebook(
        "Lab 8：端到端 Human-Centered AI 审计",
        "目标：把模型指标、拒答、人类监督和治理风险连接成部署决定。",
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
        ["higher missed-opportunity rate", "group B", 4, 4, "risk lead", "open", "pause automation; review data and workflow"],
        ["manual-review backlog", "all applicants", 4, 3, "operations", "open", "capacity limit and response-time SLA"],
        ["incorrect income proxy", "cases with missing data", 3, 4, "data owner", "open", "remove proxy or provide correction"],
        ["no appeal path", "rejected applicants", 5, 5, "program owner", "open", "create independent appeal before pilot"],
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

- 调整模型或阈值并保留自动决策；
- 将模型限制为第二意见或队列排序；
- 放弃模型，修复原有人工流程。

对每个方案说明受益者、成本承担者、新风险、监控和暂停条件。"""
            ),
            md(
                """## 最终审计结论

用以下格式完成一页结论：

- **决定：** 部署 / 限制试点 / 暂停 / 放弃
- **支持证据：**
- **反对证据与未知项：**
- **部署前必须完成：**
- **暂停触发器与负责人：**
- **受影响者的纠错与申诉：**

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
        nbf.write(contents, path)
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
