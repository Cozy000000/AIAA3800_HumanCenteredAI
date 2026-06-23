# 实验说明

先在仓库根目录运行：

```bash
python scripts/generate_data.py
jupyter lab
```

建议按编号完成实验。每个 notebook 都要求把数值结果转化为 Human-AI 系统中的设计或评估决策。
实验使用合成数据，不对应真实个人、机构或人口群体。

## 实验主题

| Lab | 主题 | 对应 slide |
|---|---|---|
| 1 | 课程导论与人类信号系统边界 | Lecture 1 |
| 2 | 视觉注意、姿态/表情识别中的阈值与差异 | Lecture 2--4 |
| 3 | 语音/音频系统中的置信度、拒识与人工复核 | Lecture 5 |
| 4 | 活动与意图推断中的标签、上下文和分歧 | Lecture 6--7 |
| 5 | 社交互动与心智建模中的多元解释 | Lecture 8、10 |
| 6 | Human-AI Interaction 与适当信任 | Lecture 11 |
| 7 | 健康场景中的隐私、安全和误用风险 | Lecture 9 |
| 8 | Human-AI Coexistence 综合设计评估 | Lecture 12 |

自动验证全部实验：

```bash
python scripts/check_notebooks.py
```
