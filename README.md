# euler-bridge — 跨域映射质量框架

> 三项目交汇 + 五常数验证：一个用欧拉公式校准的映射质量评价器

## 不是项目，是验证层

这个仓库不是你以往的"项目"。它不是另一个跨域映射。它是**你已有的三个项目（e、π、i）的验证层**——统一的三项目交汇点。

**核心问题：** 给定一个从域 A 到域 B 的映射，它的质量如何衡量？

**回答：** 用两个来自欧拉公式的恒定量衡量——**0（平移不变性）** 和 **1（缩放不变性）**。

## 框架

```
输入：域 A → 域 B 的映射候选
          │
          ▼
   mapping_quality.py              ← 核心评价器
          │
  ┌───────┼───────┐
  │       │       │
  ▼       ▼       ▼
0-检验   1-检验  DOF分析
(恒等   (结构   (信息
 保持)   保持)   效率)
          │
          ▼
    四象限报告
  Q1: 强同构      Q2: 位移保持
  Q3: 缩放保持    Q4: 弱映射
```

## 五常数在框架中的角色

| 常数 | 在映射质量中的作用 |
|------|------------------|
| **0** | 翻译不变性标尺。好的映射：f(identity_domain) = identity_codomain |
| **1** | 缩放不变性标尺。好的映射：f(a·b) = f(a)·f(b) |
| **e** | 指数骨架，提供 e^{z} 成长模式。来自 e-as-growth-constant |
| **π** | 周期标尺，U(1)相位。来自 pi-as-u1-period |
| **i** | 旋转代数生成器。来自 i-as-rotation |

## 验证案例

| 案例 | 0-分数 | 1-分数 | DOF效率 | 象限 | 含义 |
|------|--------|--------|---------|------|------|
| Euler e^{iθ}=cos+isin | 1.000 | 1.000 | 1.000 | Q1 | **黄金标准** |
| U(1)→太阳活动 R²=0.689 | 1.000 | — | 1.000 | Q2 | 保持身份但结构未知（非群） |
| U(1)→ISS阻力 r=0.07 | 1.000 | — | 0.000 | Q4 | **DOF效率=0揭示映射断裂** |

## 结构与使用

```
euler-bridge/
├── README.md
├── SKILL.md
├── bridge/
│   ├── mapping_quality.py     # 核心评价器
│   ├── invariants.py          # 0/1检验工具
│   ├── degree_of_freedom.py   # 自由度分析
│   └── deviation_signals.py   # 偏离信号库（14条）
├── case_studies/
│   ├── 01_euler_gold.py       # 欧拉黄金标准验证
│   ├── 02_u1_solar.py         # U(1)→太阳活动
│   └── 03_iss_decay.py        # U(1)→ISS轨道
├── tests/
│   └── test_quality.py        # 6个测试
└── LICENSE
```

```python
from bridge.mapping_quality import evaluate_mapping, euler_map

# 用欧拉做黄金标准校准
theta = np.linspace(-np.pi, np.pi, 500)
report = evaluate_mapping("my mapping", my_map, theta_samples, ...)
print(report.summary())  # 四象限评分
```

## 依赖

- Python 3.10+
- NumPy
- 已有项目：e-as-growth-constant, pi-as-u1-period, i-as-rotation（用于偏离信号关联）

## 许可证

MIT
