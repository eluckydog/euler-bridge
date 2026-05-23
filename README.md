# Euler Bridge：跨域映射质量框架 — Mapping Quality Framework

> 三项目交汇 · 五常数验证 | Three projects converge, five constants validate

---

## 中文

### 定位

这不是一个"项目"。它是你已有的三个项目（**e**、**i**、**π**）的验证层——统一的三项目交汇点。

把 0 和 1 从"常数"重新定义为**映射质量标尺**：

| 常数 | 作为标尺的含义 |
|------|--------------|
| **0** | **平移不变量** —— 恒等元是否被映射保持？ |
| **1** | **缩放不变量** —— 操作结构是否被映射保持？ |

**欧拉公式是黄金标准校准点：** e^{iπ}+1=0 中的五个常数在这个映射上完美工作了数百年。任何其他映射的质量都可以用它校准。

### 核心框架

```
输入：域 A → 域 B 的映射候选
          │
          ▼
   mapping_quality.py       ← 核心评价器
          │
  ┌───────┼───────┐
  │       │       │
  ▼       ▼       ▼
0-检验    1-检验  DOF分析
(恒等保持) (结构保持) (信息效率)
          │
          ▼
     四象限报告
   Q1: 强同构    Q2: 位移保持
   Q3: 缩放保持  Q4: 弱映射
```

### 验证案例

| 案例 | 0-分数 | 1-分数 | DOF效率 | 象限 | 含义 |
|------|--------|--------|---------|------|------|
| Euler e^{iθ}=cos+isin | 1.000 | 1.000 | 1.000 | Q1 | **黄金标准** |
| U(1)→太阳活动 R²=0.689 | 1.000 | — | 1.000 | Q2 | 身份保持，结构未知 |
| U(1)→ISS阻力 r=0.07 | 1.000 | — | 0.000 | Q4 | **DOF效率=0揭示映射断裂** |

### 框架边界

欧拉桥框架只回答一个问题：**"两个域之间的代数结构映射质量如何？"**

它**不回答**以下类型的问题：

| 映射类型 | 为什么不适用 | 需要什么标尺 |
|---------|------------|------------|
| **因果预测链**（如 U(1) φ → F10.7 → 大气密度 → ISS阻力） | 陪域不是群，没有结构保持可测 | C1: 因果一致性 / C2: 误差传播 / C3: 校准质量 |
| **分类/聚类映射**（如特征向量→类别标签） | 陪域是离散集合，没有代数运算 | 分类准确率 / 混淆矩阵 / 信息增益 |
| **优化/控制映射**（如状态→最优动作） | 映射由目标函数定义，不是结构约束 | 代价函数收敛 / 鲁棒性边界 / 最优性差距 |
| **时间序列预测**（如历史→未来状态） | 输入输出不对称，不是一对一的代数映射 | 预测误差 (MAE/RMSE) / 置信区间 / 长期稳定性 |

**当前框架的检查清单——用之前先问自己：**

1. **域和陪域都有代数结构吗？**（都能做"加法"或"乘法"？）
2. **你在问"这个映射保持结构吗？"而不是"这个映射有用吗？"**
3. **陪域有自然运算可以用来检验结构吗？**

三个都答"是" → 欧拉桥适用。任何一个"否" → 欧拉桥会给你一个技术上正确但误导的低分——不是映射差，是用错考试了。

### 结构与使用

```
euler-bridge/
├── README.md
├── SKILL.md
├── bridge/
│   ├── mapping_quality.py     # 核心评价器（四象限评分）
│   ├── invariants.py          # 0/1检验工具
│   ├── degree_of_freedom.py   # 自由度分析
│   └── deviation_signals.py   # 偏离信号库（14条）
├── case_studies/
│   ├── 01_euler_gold.py       # 欧拉黄金标准验证
│   ├── 02_u1_solar.py         # U(1)→太阳活动
│   └── 03_iss_decay.py        # U(1)→ISS轨道
├── tests/
│   └── test_quality.py        # 6个测试全部通过
└── LICENSE
```

```python
from bridge.mapping_quality import evaluate_mapping
import numpy as np

# 评估任意映射的质量
theta = np.linspace(-np.pi, np.pi, 500)
report = evaluate_mapping(
    "my mapping", my_map_function, theta,
    identity_domain=0.0,
    identity_codomain=np.array([1.0, 0.0]),
    operation_domain=lambda a, b: a + b,
    operation_codomain=my_codomain_multiply,
)
print(report.summary())  # 输出四象限评分
```

### 不变量诊断

```python
from bridge.invariants import check_zero_invariance, check_one_invariance
from bridge.degree_of_freedom import analyze_dof

# 检验映射是否在0处断裂
score, note = check_zero_invariance(my_map, domain_samples, zero_domain=0.0)

# 检验映射是否丢失信息
dof = analyze_dof("mapping", my_map, samples)
print(f"信息效率: {dof.info_efficiency:.3f}")  # 0=全丢失, 1=全保留
```

### 与三个项目的关系

| 项目 | 常数 | 在框架中的角色 |
|------|------|--------------|
| e-as-growth-constant | e | 自缩放骨架 → 提供指数/正态/线性系统/SIM/熵的生长模式 |
| i-as-rotation | i | 旋转代数生成器 → 提供复数/阻抗/解析信号/量子演化的旋转结构 |
| pi-as-u1-period | π | 周期标尺 → 提供U(1)对称性/太阳活动/振子链/天线阵列的周期标尺 |

### 依赖

- Python 3.10+
- NumPy
- 已有项目：e-as-growth-constant, pi-as-u1-period, i-as-rotation（用于偏离信号关联）

### 许可证

MIT

---

## English

### The Concept

This is NOT "another project." It is the **verification layer** for your three existing projects (**e**, **i**, **π**) — their unified intersection point.

It redefines 0 and 1 from "constants" into **mapping quality metrics**:

| Constant | Meaning as a metric |
|----------|--------------------|
| **0** | **Translation invariance** — is the identity element preserved by the mapping? |
| **1** | **Scale invariance** — is the operation structure preserved by the mapping? |

**Euler's formula is the gold standard calibration point:** the five constants in e^{iπ}+1=0 have worked together perfectly for centuries. Any other mapping can be calibrated against it.

### Core Framework

```
Input: mapping candidate from domain A → domain B
          │
          ▼
   mapping_quality.py       ← core evaluator
          │
  ┌───────┼───────┐
  │       │       │
  ▼       ▼       ▼
0-check   1-check  DOF analysis
(identity (structural (information
 preserved) preserved)  efficiency)
          │
          ▼
    Four-quadrant report
   Q1: Strong iso.   Q2: Identity-preserving
   Q3: Scale-preserving  Q4: Weak mapping
```

### Validated Cases

| Case | 0-score | 1-score | DOF eff. | Quadrant | Meaning |
|------|---------|---------|----------|----------|---------|
| Euler e^{iθ}=cos+isin | 1.000 | 1.000 | 1.000 | Q1 | **Gold standard** |
| U(1)→solar R²=0.689 | 1.000 | — | 1.000 | Q2 | Identity OK, structure unknown |
| U(1)→ISS drag r=0.07 | 1.000 | — | 0.000 | Q4 | **DOF=0 reveals broken mapping** |

### Framework Boundaries

The Euler bridge framework answers exactly one question: **"How well does this mapping preserve the algebraic structure between two domains?"**

It does **not** answer these other mapping quality questions:

| Mapping type | Why it doesn't fit | What metric is needed |
|-------------|-------------------|----------------------|
| **Causal prediction chain** (U(1) φ → F10.7 → density → ISS drag) | Codomain has no group operation | Causal consistency / error propagation / calibration quality |
| **Classification mapping** (features → labels) | Codomain is discrete, no algebra | Accuracy / confusion matrix / information gain |
| **Control/optimization mapping** (state → optimal action) | Mapping defined by objective, not structure | Cost convergence / robustness margin / optimality gap |
| **Time series forecast** (history → future state) | Asymmetric input/output | MAE/RMSE / confidence intervals / long-term stability |

**Checklist — ask yourself before using this framework:**

1. **Do both domain and codomain have an algebraic structure?** (Can you "add" or "multiply" elements?)
2. **Are you asking "does this mapping preserve structure?" not "is this mapping useful?"**
3. **Does the codomain have a natural operation to test against?**

Answer "yes" to all three → Euler bridge applies. Any "no" → the framework will give you a technically-correct but misleading low score — it's not a bad mapping, it's the wrong exam.

### Structure & Usage

```
euler-bridge/
├── README.md
├── SKILL.md
├── bridge/
│   ├── mapping_quality.py     # Core evaluator (four-quadrant scoring)
│   ├── invariants.py          # 0/1 diagnostic tools
│   ├── degree_of_freedom.py   # Degrees of freedom analysis
│   └── deviation_signals.py   # Deviation signal library (14 entries)
├── case_studies/
│   ├── 01_euler_gold.py       # Euler gold standard
│   ├── 02_u1_solar.py         # U(1)→solar activity
│   └── 03_iss_decay.py        # U(1)→ISS orbit
├── tests/
│   └── test_quality.py        # 6 tests, all passing
└── LICENSE
```

```python
from bridge.mapping_quality import evaluate_mapping
import numpy as np

# Evaluate any mapping
theta = np.linspace(-np.pi, np.pi, 500)
report = evaluate_mapping(
    "my mapping", my_map_function, theta,
    identity_domain=0.0,
    identity_codomain=np.array([1.0, 0.0]),
    operation_domain=lambda a, b: a + b,
    operation_codomain=my_codomain_multiply,
)
print(report.summary())  # four-quadrant score
```

### Quick Diagnostics

```python
from bridge.invariants import check_zero_invariance, check_one_invariance
from bridge.degree_of_freedom import analyze_dof

# Check if the mapping breaks at zero
score, note = check_zero_invariance(my_map, domain_samples, zero_domain=0.0)

# Check if the mapping loses information
dof = analyze_dof("mapping", my_map, samples)
print(f"Information efficiency: {dof.info_efficiency:.3f}")  # 0=all lost, 1=all preserved
```

### Relationship to Three Projects

| Project | Constant | Role in Framework |
|---------|----------|-------------------|
| e-as-growth-constant | e | Self-scaling skeleton → provides e^{z} growth patterns |
| i-as-rotation | i | Rotation-algebra generator → provides complex number/quantum evolution structures |
| pi-as-u1-period | π | Period scale → provides U(1) symmetry/solar cycle structures |

### Dependencies

- Python 3.10+
- NumPy
- Companion projects: e-as-growth-constant, pi-as-u1-period, i-as-rotation

### License

MIT
