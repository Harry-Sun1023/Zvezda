# Zvezda — 简化恒星结构模型 / Simplified Stellar Structure Model

**v1.0.0** 

Zvezda 是一个面向教学与快速验证的**简化恒星结构计算程序**，覆盖 **0.7 – 2.0 M☉ 主序星**。
Zvezda is a **simplified stellar structure code** for teaching and rapid validation of
main-sequence stars in the range **0.7 – 2.0 M☉**.

---
# Notice/注意
**本代码使用了AI（deepseek v 4.0/flash）辅助搜索资料、编写代码**
**This code is completed with the assistance of AI (deepseek v 4.0/flash)**
---

## 目录 / Table of Contents

1. [特性 / Features](#features)
2. [物理模型与基本假设 / Physics & Assumptions](#physics)
3. [算法 / Algorithm](#algorithm)
4. [误差分析 / Error Analysis](#errors)
5. [安装与使用 / Installation & Usage](#usage)
6. [已知限制 / Known Limitations](#limitations)
7. [未来改进 / Future Work](#future)
8. [参考文献 / References](#references)

---

## 1. 特性 / Features

- **严格物理**：仅使用恒星结构基本方程，无唯象修正（除 MLT 对流与组分假设外）
  Strict physics: only the basic stellar structure equations, no ad-hoc corrections
  (except MLT convection and the composition profile).
- **不透明度**：官方 **OPAL GN93 表**双线性插值（CITA 镜像 Gz020.x70 / Gz020.x35）+ 物理正确的 **H⁻ 低温支路**（T < 10⁴ K）
  Opacity: official **OPAL GN93 tables** (CITA mirror) with bilinear interpolation
  + a physically-correct **H⁻ low-temperature branch** (T < 10⁴ K).
- **核产能**：pp 链（Prialnik）+ CNO 循环（现代 **LUNA** 系数）+ Salpeter 弱屏蔽 + 中微子损失
  Nuclear energy: pp chain (Prialnik) + CNO cycle (modern **LUNA** rates)
  + Salpeter weak screening + neutrino losses.
- **MLT 对流**（Böhm-Vitense 1958，α = 1.7）；**Eddington 灰光球边界条件**（τ = 2/3）
  MLT convection (α = 1.7); Eddington grey photosphere BC (τ = 2/3).
- **GUI**（tkinter + sv-ttk 主题，可取消计算/保存 PNG/复制结果）与 **CLI**（单星/扫描）
  GUI (tkinter + sv-ttk theme; cancel / save PNG / copy) and CLI (single star / scan).

---

## 2. 物理模型与基本假设 / Physics & Assumptions

### 2.1 基本方程 / Basic Equations（质量坐标 / mass coordinate）

| 方程 / Equation | 形式 / Form |
|---|---|
| 流体静力学平衡 / Hydrostatic equilibrium | dP/dm = −Gm / (4π r⁴) |
| 质量连续性 / Mass continuity | dr/dm = 1 / (4π r² ρ) |
| 能量守恒 / Energy conservation | dL/dm = ε |
| 能量传输 / Energy transport | dT/dm = ∇ · (T/P) · dP/dm |

### 2.2 状态方程 / Equation of State

理想气体 + 辐射压，电子简并压**关闭**（主序星 < 2 M☉ 可忽略）：

> P = ρkT/(μ m_H) + (a_rad T⁴)/3

部分电离区（T < 10⁵ K）用 Saha 方程求解电离分数，并数值微分得到真实的
绝热梯度 ∇_ad 与比热 c_P（含电离能，可较理想气体大 5–10 倍）。

Ideal gas + radiation pressure; electron degeneracy is **neglected**
(negligible for MS stars < 2 M☉). Partial ionization is treated via Saha
equations; ∇_ad and c_P (including ionization energy) come from numerical
differentiation of the thermodynamic state.

### 2.3 不透明度 / Opacity

| 温度区间 / Range | 模型 / Model |
|---|---|
| T < 5000 K | H⁻ 支路 κ ∝ ρ^0.5·(T/5800)^9，电子散射托底 κ_e = 0.2(1+X) |
| 5000 – 6500 K | log 空间线性混合接缝 |
| T ≥ 6500 K | OPAL GN93 表 (logT, logR) 双线性插值 log₁₀ κ，X=0.70/0.35 按 log κ 插值 |

### 2.4 核产能 / Nuclear Energy Generation

- ε_pp：Prialnik 2.38×10⁶ 系数，×0.975 中微子损失
- ε_CNO：现代 LUNA 4.33×10²⁷ 系数（= Woosley 值），×0.94 中微子损失
- 弱屏蔽：Λ = 0.132·√(1+X)·ρ^0.5·T6^−1.5

### 2.5 组分剖面 / Composition Profile

假设所有恒星**同年龄（4.5 Gyr）**，核心氢丰度按主序寿命标度
（τ_MS ∝ M/L ∝ M^−2.5）：

- X_core 由质量决定（`_get_x_core`），太阳取 0.34（BS05 现今值）
- X(m) 为指数几何拟合：核心 X_core → 包层 X = 0.70

All stars share the same age (4.5 Gyr); the core H abundance scales with the
main-sequence lifetime. X(m) is an exponential geometric profile.

---

## 3. 算法 / Algorithm

### 3.1 求解框架：2 参数向内打靶 / 2-Parameter Inward Shooting

自由参数 **(R, L)**（半径与光度）。从 **Eddington 光球层**（τ = 2/3，
P_photo = (2/3)g/κ，T = T_eff）**向内** RK4 积分至 m_fit = 1% M，
在拟合点匹配中心级数展开：

- **f1** = ln(r_fit / r_expected) —— 中心半径/密度一致性
- **f2** = ln(L_nuclear / L_surf) —— 能量守恒（连续残差，避免 ε∝T⁴ 的不连续）

**为何向内而非向外**：向外积分存在辐射双稳态（高 T → 高 T⁴ → 浅 ∇_rad →
T 保持高温），会困在 T≈15 MK 的非物理分支；向内从冷表面出发温度自然上升。

Free parameters **(R, L)**. Integration starts at the Eddington photosphere
(τ = 2/3) and runs **inward** with RK4 to m_fit = 1% M, matching the central
series expansion there. **Why inward instead of outward**: outward integration
has a radiative bistability (positive feedback keeps T high) that traps the
solution on a non-physical hot branch.

### 3.2 数值积分 / Numerical Integration

RK4 + 自适应步长，质量坐标（dm < 0），四重步长限制：

> dm = min(0.1·dm_P, 0.05·dm_r, 0.05·dm_L, dm_T, dm_ceiling)

- fast_mode（残差求值用）：dm_r / dm_L 加地板（3e-3·M），避免表面层与内核
  L≈0 交叉区的步长坍缩
- 全精度模式（最终剖面用）

### 3.3 求解器 / Solver

- `scipy.optimize.least_squares`（TRF，数值 Jacobian，diff_step = 0.05）
- **2 起点**多起始优化 + 精细化（diff_step = 0.02，max_nfev = 20+10+40）
- **局部收紧兜底**：宽 bounds 下卡次优极小（cost ≥ 0.05）时，以当前解为中心
  收紧 bounds（R±20%, L[−20%,+30%]）重试 —— 实测修复 0.8 M☉（cost 0.088 → 0.001）
- **收敛判据**：cost < 0.05 且 T_c ∈ [5, 35] MK、ρ_c ∈ [10, 1000] g/cm³
- 支持可选 `cancel_event`（GUI 取消，不影响 CLI）

### 3.4 效率 / Performance

- 单次残差求值 0.6 – 0.8 s（修复步长坍缩后：慢点 17.4 s/15001 步 → 0.7 s/470–634 步）
- 单质量完整求解 20 – 50 s；全 8 段扫描 ~5.5 min

---

## 4. 误差分析 / Error Analysis

### 4.1 太阳基准（1.0 M☉）vs SSM / Solar Benchmark vs SSM

| 参数 / Parameter | 模型 / Model | SSM (BS05) | 误差 / Error |
|---|---|---|---|
| L (L☉) | 1.060 | 1.000 | **+6.0%** |
| T_eff (K) | 5679 | 5778 | **−1.7%** |
| T_c (MK) | 15.33 | 15.7 | **−2.3%** |
| ρ_c (g/cm³) | 178.7 | ~162 | **+10%** |

### 4.2 全质量段扫描（X = 0.7, Z = 0.02，全部收敛）/ Full Scan (all converged)

*（2026-08-16 光度改进后，X_core 近 ZAMS 曲线 + 对流核均匀化）*

| M (M☉) | X_core | T_c (MK) | ρ_c | R (R☉) | L (L☉) | T_eff (K) | cost | 判定 / Verdict |
|---|---|---|---|---|---|---|---|---|
| 0.7 | 0.34 | 12.02 | 133.6 | 0.697 | 0.187 | 4543 | 0.009 | L −15%（基线 −31%） |
| 0.8 | 0.34 | 12.76 | 133.8 | 0.770 | 0.337 | 5012 | 0.024 | L −11%（基线 −19%） |
| 0.9 | 0.34 | 15.29 | 183.8 | 0.924 | 0.648 | 5385 | 0.003 | L +18%（折中，记录） |
| 1.0 | 0.34 | 15.33 | 178.7 | 1.063 | 1.060 | 5679 | 0.000 | 良好 / good |
| 1.2 | 0.47 | 18.34 | 138.7 | 1.349 | 2.370 | 6165 | 0.000 | L +25%（基线 +53%） |
| 1.5 | 0.60 | 19.81 | 97.1 | 1.504 | 5.647 | 7254 | 0.000 | L +9%（基线 +32%） |
| 1.8 | 0.65 | 21.18 | 76.6 | 1.586 | 11.458 | 8428 | 0.001 | L +15%（基线 +44%） |
| 2.0 | 0.67 | 21.81 | 68.0 | 1.630 | 17.266 | 9212 | 0.000 | L +28%（基线 +62%） |

### 4.3 误差来源 / Error Budget

| 来源 / Source | 量级 / Magnitude | 状态 / Status |
|---|---|---|
| 不透明度（原解析拟合 vs OPAL 表） | 80.6% 网格点偏差 >20% | ✅ 已修复（表插值，偏差仅插值级） |
| H⁻ 温度依赖方向错误 | 3000–5000 K 高估 1–3 量级 | ✅ 已修复（∝T⁹） |
| ε_CNO 系数 / 中微子因子 | 高估 2 倍 / 损失高估 4.4 倍 | ✅ 已修复（LUNA 4.33e27, ×0.94） |
| `_round_sig` 缓存不连续 | 破坏优化器梯度 → 不收敛 | ✅ 已缓解（惩罚平滑化） |
| **演化阶段错位（X_core 模型）** | 高质量端 L 偏高 20–100%、低质量端偏低 19–31% | ✅ 已修复（近 ZAMS 曲线，全段 ≤30%） |
| **对流核组分未均匀化（P3 结构）** | 高质量端 L 残余偏高 | ✅ 已修复（对流核内 X 均匀化） |

**光度改进说明（2026-08-16）**：X_core 敏感性实验表明 X_core 低 → 核心 μ 高 →
核心过热 → ε（CNO∝T¹⁸）放大 → L 偏高。将 `_get_x_core` 由"同年龄 4.5 Gyr"改为
"主序带内合理阶段"曲线（M≤1 → 0.34；M>1 缓升至 ~0.67 近 ZAMS），并引入
`_X_profile` 对流核内均匀混合（m < m_cc 时 X = X_core）。结果：高质量端 L 偏差
从 +32~+62% 收敛到 **+9~+28%**；低质量端从 −19~−31% 改善到 −11~−15%；太阳基准不变。
0.9 M☉ 为已知折中（+18%，pp 主导区 X_core 单一值所致）。残余偏差归因：
核心 T 结构 / L 自洽 3 参数法（后续工作）。

Key diagnosis: X_core-low → high core μ → hotter core → amplified ε (CNO T^18) → high L.
Replacing the "same-age 4.5 Gyr" X_core model with a near-ZAMS curve + uniform
convective-core mixing reduced the high-mass L bias from +32~+62% to +9~+28%,
and the low-mass L deficit from −19~−31% to −11~−15%; the solar benchmark is
unchanged. The 0.9 M☉ case is a recorded compromise (+18%).

---

## 5. 安装与使用 / Installation & Usage

### 依赖 / Dependencies

- Python 3.8+，numpy，scipy，matplotlib
- GUI 需 tkinter（Windows/Linux 标准库）；**sv-ttk 可选**（现代主题，
  缺失时自动回退系统主题）：`pip install sv-ttk`/GUI requires tkinter and sv-ttk (optional)
- 确保两份opal表格与代码处于同一目录下/ensure both opal tables are in the same directory as the code.
### 运行 / Run

```bash
python star_test.py --gui            # 图形界面 / GUI (default)
python star_test.py --M 1.0 --X 0.7  # 单星计算 / single star
python star_test.py --scan           # 全质量段扫描 / mass scan
python star_test.py --M 1.0 --nosave # 不保存剖面图 / no profile image
```
GUI 支持滑杆调参（M/X/Z）、运行计时、
取消计算、保存 PNG、复制结果、Enter/Esc 快捷键。

### 验证脚本 / Validation Scripts

```bash
python verify_formulas.py   # 公式/表插值核验 (OPAL 中位数比值 1.0000)
python scan_models.py       # 0.7–2.0 M☉ 全段扫描
python step3b_diagnose.py   # 能量自洽 / 对流判据 / X_core 敏感性诊断
```

---

## 6. 已知限制 / Known Limitations

1. **高质量端光度系统性偏高**（1.2–2.0 M☉，20–100%）：未建模对流核 + X(m) 为几何拟合
   High-mass luminosity bias: convective core not modeled; X(m) is a geometric fit.
2. **同年龄假设**：2 M☉ 恒星 4.5 Gyr 已接近/离开主序，仍按主序建模
   Same-age assumption: 2 M☉ is near/off the MS at 4.5 Gyr but is modeled as MS.
3. **简化光球**：灰光球 Eddington BC（τ = 2/3），无真实大气/谱线
   Grey Eddington photosphere; no real atmosphere or line blanketing.
4. **L 为自由参数**（打靶拟合），非由 ∫εdm 直接自洽决定
   L is a free (shooting) parameter, not derived self-consistently from ∫εdm.
5. **MLT α = 1.7 为太阳校准**，未对其它质量段重校准
   MLT α = 1.7 calibrated on the Sun only.

---

## 7. 未来改进 / Future Work

按优先级 / By priority:

1. **演化自洽的 X(m) 剖面**：以核燃烧产率 + 对流混合替代指数几何拟合
   Physically-evolved X(m) profile (burning yield + convective mixing).
2. **对流核**：对 M ≳ 1.2 M☉ 引入 CNO 驱动对流核（混合长或对流混合处理）
   Convective cores for M ≳ 1.2 M☉ (CNO-driven).
3. **L 自洽（3 参数法）**：光度由 L = ∫ε dm 决定，能量守恒残差升级为全程约束
   Self-consistent L via ∫ε dm (3-parameter method); energy conservation as a
   global constraint.
4. **中心区数值覆盖**：积分延伸到 m→0（级数仅作积分起点）
   Numerically integrate the core down to m→0 (series as start only).
5. **并行化扫描**：多进程并行求解各质量段
   Parallel mass scans (multi-process).
6. **更完整的组分/金属度覆盖**：按 Z 插值 OPAL 表（当前 Z=0.02 固定）
   Z-interpolated OPAL tables (currently Z = 0.02 fixed).

---

## 8. 参考文献 / References

1. Iglesias & Rogers 1996, ApJ 464, 943 — OPAL opacity tables
2. Seaton & Badnell 2004, MNRAS 354, 457 — OP vs OPAL, Fe Z-bump
3. Bahcall & Pinsonneault 2004, PhRvL 92, 121301 — BS05 standard solar model
4. Adelberger et al. 2011, RvMP 83, 195 — solar fusion rates (pp, CNO)
5. Prialnik 2000, *Introduction to the Theory of Stellar Structure and Evolution*
6. Kippenhahn, Weigert & Weiss 2012, *Stellar Structure and Evolution* (§7, §11, §18)
7. Caughlan & Fowler 1988, ADNDT 40, 283 — nuclear reaction rates
8. Salpeter 1954, AuJPh 7, 373 — weak screening
9. Böhm-Vitense 1958, ZA 46, 108 — mixing length theory
10. LUNA Collaboration 2006/2008 — ¹⁴N(p,γ)¹⁵O S(0) ≈ 1.68 keV·b

---
