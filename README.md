# Zvezda — 简化恒星结构模型

**Simplified Stellar Structure Model** · v1.0.0

Zvezda 是一个面向教学与快速验证的**简化恒星结构计算程序**，覆盖 **0.7 – 2.0 M☉ 主序星**。
Zvezda is a **simplified stellar structure code** for teaching and rapid validation of
main-sequence stars in the range **0.7 – 2.0 M☉**.

> **声明 / Notice**
> 本代码使用 AI（DeepSeek V4.0/Flash）辅助检索资料与编写代码。
> This code was developed with AI assistance (DeepSeek V4.0/Flash) for research and coding.

---

## 目录 / Table of Contents

- [特性 / Features](#特性--features)
- [物理模型 / Physics](#物理模型--physics)
  - [基本方程](#基本方程--basic-equations)
  - [状态方程](#状态方程--equation-of-state)
  - [不透明度](#不透明度--opacity)
  - [核产能](#核产能--nuclear-energy-generation)
  - [组分剖面](#组分剖面--composition-profile)
- [算法 / Algorithm](#算法--algorithm)
  - [求解框架](#求解框架--shooting-framework)
  - [数值积分](#数值积分--numerical-integration)
  - [求解器](#求解器--solver)
  - [效率](#效率--performance)
- [误差分析 / Error Analysis](#误差分析--error-analysis)
  - [太阳基准](#太阳基准--solar-benchmark)
  - [全质量段扫描](#全质量段扫描--full-mass-scan)
  - [误差预算](#误差预算--error-budget)
- [安装与使用 / Installation and Usage](#安装与使用--installation-and-usage)
  - [依赖](#依赖--dependencies)
  - [运行](#运行--run)
  - [命令行参数](#命令行参数--cli-options)
  - [打包](#打包--packaging)
- [仓库结构 / Repository Layout](#仓库结构--repository-layout)
- [已知限制 / Known Limitations](#已知限制--known-limitations)
- [未来改进 / Future Work](#未来改进--future-work)
- [参考文献 / References](#参考文献--references)

---

## 特性 / Features

- **严格物理**：仅使用恒星结构基本方程，无唯象修正（除 MLT 对流与组分假设外）
  Strict physics: only the basic stellar structure equations, no ad-hoc corrections
  (except MLT convection and the composition profile).
- **不透明度**：官方 **OPAL GN93 表**双线性插值（T ≥ 6500 K）+ 物理正确的
  **H⁻ 低温支路**（T < 5000 K），中间 5000–6500 K 为 log 空间平滑接缝
  Opacity: official **OPAL GN93 tables** with bilinear interpolation (T ≥ 6500 K)
  + a physically-correct **H⁻ low-temperature branch** (T < 5000 K), blended in
  log space over 5000–6500 K.
- **核产能**：pp 链（Prialnik）+ CNO 循环（现代 **LUNA** 系数）+ Salpeter 弱屏蔽 + 中微子损失
  Nuclear energy: pp chain (Prialnik) + CNO cycle (modern **LUNA** rates)
  + Salpeter weak screening + neutrino losses.
- **对流**：MLT（Böhm-Vitense 1958，α = 1.7）；表面用 **Eddington 灰光球边界条件**（τ = 2/3）
  Convection: MLT (α = 1.7); **Eddington grey photosphere BC** at the surface (τ = 2/3).
- **双入口**：**GUI**（tkinter + sv-ttk，可取消、存 PNG、复制结果）与
  **CLI**（单星计算 / 全质量段扫描）
  Two entry points: a tkinter **GUI** (cancel / save PNG / copy) and a **CLI**
  (single star / full mass scan).

## 物理模型 / Physics

### 基本方程 / Basic Equations

采用质量坐标（mass coordinate），四个一阶常微分方程：

| 方程 / Equation | 形式 / Form |
| --- | --- |
| 流体静力学平衡 / Hydrostatic equilibrium | dP/dm = −Gm / (4π r⁴) |
| 质量连续性 / Mass continuity | dr/dm = 1 / (4π r² ρ) |
| 能量守恒 / Energy conservation | dL/dm = ε |
| 能量传输 / Energy transport | dT/dm = ∇ · (T/P) · dP/dm |

### 状态方程 / Equation of State

理想气体 + 辐射压，电子简并压**关闭**（主序星 < 2 M☉ 可忽略）：

> P = ρkT/(μ m_H) + a_rad T⁴/3

部分电离区（T < 10⁵ K）用 Saha 方程求解 H / He 电离分数与 H₂ 解离分数，
并对热力学态做数值微分得到真实的绝热梯度 ∇_ad 与比热 c_P（含电离能，
可较理想气体大 5–10 倍）。密度由 (P, T) 的不动点迭代自洽反解。

Ideal gas + radiation pressure; electron degeneracy is **neglected** (negligible for
MS stars < 2 M☉). Partial ionization is handled via Saha equations plus H₂
dissociation; ∇_ad and c_P (including ionization energy) come from numerical
differentiation of the thermodynamic state. Density is solved self-consistently
from (P, T) by fixed-point iteration.

### 不透明度 / Opacity

| 温度区间 / Range | 模型 / Model |
| --- | --- |
| T < 5000 K | H⁻ 支路 κ ∝ ρ^0.5·(T/5800)^9，电子散射托底 κ_e = 0.2(1+X) |
| 5000 – 6500 K | log 空间线性混合接缝（H⁻ 支路 ↔ OPAL 表） |
| T ≥ 6500 K | OPAL GN93 表 (logT, logR) 双线性插值 log₁₀κ，X=0.70/0.35 按 logκ 插值 |

OPAL 表来自 CITA 镜像的 `Gz020.x70` / `Gz020.x35`（Z = 0.02），
在本仓库中已转换为 `opal_gn93_x70.npz` / `opal_gn93_x35.npz`（仅含
`logT` / `logR` / `logKappa` 三个数组）。不透明度设 1000 cm²/g 上限，仅用于防数值发散。

### 核产能 / Nuclear Energy Generation

| 项 / Term | 表达式与系数 / Expression |
| --- | --- |
| ε_pp | Prialnik 系数 2.38×10⁶，含多项式 g(T6)，×0.975 中微子损失 |
| ε_CNO | LUNA 系数 4.33×10²⁷（= Woosley 值），×0.94 中微子损失 |
| 弱屏蔽 | Λ = 0.132·√(1+X)·ρ^0.5·T6^−1.5（Salpeter，上限 0.5） |

### 组分剖面 / Composition Profile

核心氢丰度按质量由 `_get_x_core` 给出，取"主序带内合理阶段"而非同一年龄：

| 质量 / Mass | X_core |
| --- | --- |
| M ≤ 1.0 M☉ | 0.34（太阳半主序值） |
| M > 1.0 M☉ | 0.34 + 0.34·tanh((M/M☉ − 1)/0.50)，趋近 ~0.67（近 ZAMS） |

对流核内组分**均匀**（X = X_core）；核外为指数过渡到包层原初值 X = 0.70：

```text
X(m) = X_core                                        (m < m_cc)
X(m) = X_surf − (X_surf − X_core)·exp(−(m/M − m_cc)/0.10)   (m ≥ m_cc)
```

其中 m_cc/M = 0.13·(M/M☉ − 1)（M > 1 时，否则为 0）。

## 算法 / Algorithm

### 求解框架 / Shooting Framework

自由参数为 **(R, L)**。从 **Eddington 光球层**（τ = 2/3，P_photo = (2/3)g/κ，T = T_eff）
**向内**用 RK4 积分至 m_fit = 1% M，在拟合点施加两个残差：

- **f1** = ln(r_fit / r_expected)：中心半径 / 密度一致性
- **f2** = ln(L_nuclear / L_surf)：能量守恒（连续残差，避免 ε ∝ T⁴ 的不连续）

**为何向内而非向外**：向外积分存在辐射双稳态（高 T → 高 T⁴ → 浅 ∇_rad →
T 保持高温），会困在 T ≈ 15 MK 的非物理分支；向内从冷表面出发温度自然上升。

Integration starts at the Eddington photosphere (τ = 2/3) and runs **inward** with
RK4 to m_fit = 1% M. **Why inward instead of outward**: outward integration has a
radiative bistability (high T → high T⁴ → shallow ∇_rad → T stays high) that traps
the solution on a non-physical hot branch.

### 数值积分 / Numerical Integration

RK4 + 自适应步长，质量坐标（dm < 0），四重步长限制：

> dm = min(0.1·dm_P, 0.05·dm_r, 0.05·dm_L, dm_T, dm_ceiling)

- `fast_mode`（仅残差求值）：dm_r / dm_L 加地板（3×10⁻³ M），避免表面层与内核
  L≈0 交叉区的步长坍缩
- 全精度模式：用于最终输出剖面

### 求解器 / Solver

- `scipy.optimize.least_squares`（TRF，数值 Jacobian，diff_step = 0.05）
- **2 起点**多起点优化 + 精细化（diff_step = 0.02）
- **局部收紧兜底**：宽边界下卡在次优极小（cost ≥ 0.05）时，以当前解为中心收紧
  边界（R −22%/+18%，L −22%/+26%）重试
- **收敛判据**：cost < 0.05 且 T_c ∈ [5, 35] MK、ρ_c ∈ [10, 1000] g/cm³
- GUI 通过 `cancel_event` 支持中断，CLI 不受影响

### 效率 / Performance

- 单次残差求值 0.6 – 0.8 s
- 单质量完整求解 20 – 50 s
- 全 8 段扫描约 5.5 min

## 误差分析 / Error Analysis

### 太阳基准 / Solar Benchmark

1.0 M☉ 与标准太阳模型（BS05 / BP2000，GS98 组分）对比：

| 参数 / Parameter | 模型 / Model | SSM | 误差 / Error |
| --- | --- | --- | --- |
| L (L☉) | 1.060 | 1.000 | **+6.0%** |
| T_eff (K) | 5679 | 5778 | **−1.7%** |
| T_c (MK) | 15.33 | 15.70 | **−2.3%** |
| ρ_c (g/cm³) | 178.7 | ≈152 | **+17.6%** |

### 全质量段扫描 / Full Mass Scan

X = 0.7、Z = 0.02，全部收敛（2026-08-16 光度改进后）：

| M (M☉) | X_core | T_c (MK) | ρ_c | R (R☉) | L (L☉) | T_eff (K) | cost | 判定 / Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.7 | 0.34 | 12.02 | 133.6 | 0.697 | 0.187 | 4543 | 0.009 | L −15%（基线 −31%） |
| 0.8 | 0.34 | 12.76 | 133.8 | 0.770 | 0.337 | 5012 | 0.024 | L −11%（基线 −19%） |
| 0.9 | 0.34 | 15.29 | 183.8 | 0.924 | 0.648 | 5385 | 0.003 | L +18%（已知折中） |
| 1.0 | 0.34 | 15.33 | 178.7 | 1.063 | 1.060 | 5679 | 0.000 | 良好 / good |
| 1.2 | 0.47 | 18.34 | 138.7 | 1.349 | 2.370 | 6165 | 0.000 | L +25%（基线 +53%） |
| 1.5 | 0.60 | 19.81 | 97.1 | 1.504 | 5.647 | 7254 | 0.000 | L +9%（基线 +32%） |
| 1.8 | 0.65 | 21.18 | 76.6 | 1.586 | 11.458 | 8428 | 0.001 | L +15%（基线 +44%） |
| 2.0 | 0.67 | 21.81 | 68.0 | 1.630 | 17.266 | 9212 | 0.000 | L +28%（基线 +62%） |

### 误差预算 / Error Budget

| 来源 / Source | 量级 / Magnitude | 状态 / Status |
| --- | --- | --- |
| 不透明度（原解析拟合 vs OPAL 表） | 80.6% 网格点偏差 > 20% | 已修复（改为表插值） |
| H⁻ 温度依赖方向错误 | 3000–5000 K 高估 1–3 个量级 | 已修复（∝ T⁹） |
| ε_CNO 系数 / 中微子因子 | 高估 2 倍 / 损失高估 4.4 倍 | 已修复（LUNA 4.33e27，×0.94） |
| `_round_sig` 缓存不连续 | 破坏优化器梯度 → 不收敛 | 已缓解（惩罚平滑化） |
| 演化阶段错位（X_core 模型） | 高质量端 L 偏高 20–100% | 已改善（近 ZAMS 曲线，全段 ≤ 30%） |
| 对流核组分未均匀化 | 高质量端 L 残余偏高 | 已修复（对流核内 X 均匀化） |

**光度改进说明（2026-08-16）**：X_core 敏感性实验表明 X_core 低 → 核心 μ 高 →
核心过热 → ε（CNO ∝ T¹⁸）放大 → L 偏高。将 `_get_x_core` 由"同年龄 4.5 Gyr"
改为"主序带内合理阶段"曲线（M ≤ 1 → 0.34；M > 1 缓升至 ~0.67 近 ZAMS），并引入
`_X_profile` 对流核内均匀混合（m < m_cc 时 X = X_core）。结果：高质量端 L 偏差
从 +32~+62% 收敛到 **+9~+28%**；低质量端从 −19~−31% 改善到 **−11~−15%**；
太阳基准不变。0.9 M☉ 为已知折中（+18%，pp 主导区 X_core 取单一值所致）。

## 安装与使用 / Installation and Usage

### 依赖 / Dependencies

- Python 3.8+
- `numpy`、`scipy`、`matplotlib`
- GUI 需要 `tkinter`（Windows / Linux 标准库）
- `sv-ttk` **可选**：现代主题，缺失时自动回退系统主题（`pip install sv-ttk`）

`opal_gn93_x70.npz` 与 `opal_gn93_x35.npz` 应与 `Zvezda.py` 放在同一目录
（脚本会优先读取外部表；两个表也已以 base64 内嵌在代码中作为兜底，
因此缺表时仍可运行，只是少了外部表优先权）。

### 运行 / Run

```bash
python Zvezda.py                              # 图形界面（默认）/ GUI (default)
python Zvezda.py --gui                        # 显式启动 GUI
python Zvezda.py --M 1.0 --X 0.7              # 单星计算 / single star
python Zvezda.py --M 1.0 --X 0.7 --nosave     # 单星计算，不输出剖面图
python Zvezda.py --scan                       # 全质量段扫描 / mass scan
```

GUI 支持滑杆调参（M / X / Z）、运行计时、取消计算、保存 PNG、复制结果，
以及 Enter（运行）/ Esc（取消）快捷键。

自检方式：`python Zvezda.py --M 1.0 --X 0.7` 应复现
T_c ≈ 15.33 MK、L ≈ 1.060 L☉、cost ≈ 4×10⁻⁵。

### 命令行参数 / CLI Options

| 参数 / Option | 说明 / Description |
| --- | --- |
| `--M` | 恒星质量（0.7 – 2.0 M☉）/ stellar mass |
| `--X` | 氢质量分数（0.70 – 0.80，默认 0.70）/ H mass fraction |
| `--Z` | 金属丰度（默认 0.02）/ metallicity |
| `--nosave` | 不输出剖面图 PNG / skip the profile image |
| `--scan` | 扫描 0.7 – 2.0 M☉ 并打印汇总表 / mass scan |
| `--gui` | 启动 GUI（无其它参数时为默认）/ launch the GUI |

CLI 单星模式会把剖面图写到**当前工作目录**：
`stellar_profile_M{M}_X{X}.png`。

### 打包 / Packaging

两个 PyInstaller spec 均已改为相对本目录解析路径，可在任意机器上构建：

```bash
pyinstaller Zvezda.spec       # 窗口版（console=False）
pyinstaller Zvezda_cli.spec   # 控制台版（console=True，便于看 stdout）
```

`zvezda_pyi_hook.py` 是运行时 hook：窗口模式下 `sys.stdout` / `sys.stderr` 为 `None`，
hook 会用空写入器替换，避免 `print()` 崩溃，并把未捕获异常写入 exe 同级的
`zvezda_error.log`。

## 仓库结构 / Repository Layout

| 文件 / File | 说明 / Description |
| --- | --- |
| `Zvezda.py` | 主程序，单文件（物理、求解器、绘图、GUI、CLI）/ single-file main program |
| `opal_gn93_x70.npz` | OPAL GN93 表，X = 0.70 / OPAL GN93 table at X = 0.70 |
| `opal_gn93_x35.npz` | OPAL GN93 表，X = 0.35 / OPAL GN93 table at X = 0.35 |
| `Zvezda.spec` | GUI 打包配置 / windowed PyInstaller spec |
| `Zvezda_cli.spec` | CLI 打包配置 / console PyInstaller spec |
| `zvezda_pyi_hook.py` | 打包运行时 hook / PyInstaller runtime hook |
| `requirements.txt` | Python 依赖 / dependencies |
| `.gitignore` | 忽略构建产物、图片、缓存 / build artefacts, images, caches |

## 已知限制 / Known Limitations

1. **高质量端光度偏高（1.2–2.0 M☉，+9 ~ +28%）**：对流核边界 m_cc 为经验式，
   X(m) 为拟合剖面，非演化自洽求解。
2. **组分非演化结果**：X_core 由质量经验给出，未由核燃烧 + 对流混合演化得到；
   0.9 M☉ 处 +18% 的偏光是该近似的已知折中。
3. **简化光球**：灰光球 Eddington BC（τ = 2/3），无真实大气、无谱线覆盖。
4. **L 为自由参数**：由打靶拟合确定，而非由 ∫ε dm 直接自洽决定（残差 f2 仅作约束）。
5. **MLT α = 1.7 为太阳校准值**，未对其它质量段重新标定。
6. **Z 不影响 OPAL 不透明度**：内置表固定 Z = 0.02，`--Z` 只影响 EOS、电离与
   CNO 速率；Z 插值需要多组分 OPAL 表（未实现）。
7. **中心区为级数外推**：m < 1% M 不参与 RK4 积分，由中心级数展开 + 光度归一化
   拼接，仅作可视化与 T_c / ρ_c 估计。
8. **单星求解耗时数十秒**，无并行；扫描为串行。

## 未来改进 / Future Work

按优先级 / By priority:

1. **演化自洽的 X(m) 剖面**：以核燃烧产率 + 对流混合替代经验曲线。
2. **自洽的对流核边界**：用 Schwarzschild 判据实时定位 m_cc，替代经验式。
3. **L 自洽（3 参数法）**：光度由 L = ∫ε dm 决定，能量守恒残差升级为全程约束。
4. **中心区数值覆盖**：积分延伸到 m → 0（级数仅作积分起点）。
5. **多组分 OPAL 表**：按 Z 插值，取代固定 Z = 0.02。
6. **并行化扫描**：多进程并行求解各质量段。

## 参考文献 / References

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
