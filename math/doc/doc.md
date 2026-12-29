# ae_math

> Target: `windows-x86_64-gnu`

`ae/math` 是 aelang 官方纯算法数学库，零操作系统依赖、零外部 `libm` 符号依赖，跨 Windows / Linux / macOS 输出一致的 IEEE 754 数值结果。

- `sqrt`、`fma`、`mul_add`、`floor`、`ceil`、`trunc`、`round_even` 直接转发至 `core` 的 `Intrinsics` 硬件原语（无对应硬件指令时由编译器透明回退至纯 aelang 精确软件实现），其余函数均以纯 aelang 位运算与高精度数值算法实现。
- 命名遵循按类型显式后缀约定（`*_f64`、`*_f32`、`*_u64`、`*_u32`、`*_usize`、`*_i64`、`*_i32`、`*_isize`）。
- 取整、浮点分解/缩放、余数、`fma` 与 `next_after`/`next_up`/`next_down` 为精确 IEEE 754 实现（0 ULP 误差）；超越函数与特殊函数（指对数、三角与半周期 `sinpi`/`cospi`、反三角、双曲、幂、立方根、`erf`/`erfc`、`lgamma`/`tgamma`）均完整处理 `±0.0`、`±Inf`、`NaN` 与次正规数边界。

## Index

### Types

| Name | Kind | Summary |
| --- | --- | --- |
| [`FrexpF32`](#struct-frexpf32) | `struct` | `frexp_f32` 的分解结果：`x == mantissa * 2^exponent`。 |
| [`FrexpF64`](#struct-frexpf64) | `struct` | `frexp_f64` 的分解结果：`x == mantissa * 2^exponent`。 |
| [`LgammaF32`](#struct-lgammaf32) | `struct` | `lgamma_f32` 的结果：包含 `ln(\|Γ(x)\|)` 与 `Γ(x)` 的符号（线程安全，无全局 `signgam`）。 |
| [`LgammaF64`](#struct-lgammaf64) | `struct` | `lgamma_f64` 的结果：包含 `ln(\|Γ(x)\|)` 与 `Γ(x)` 的符号（线程安全，无全局 `signgam`）。 |
| [`ModfF32`](#struct-modff32) | `struct` | `modf_f32` 的分解结果：`x == integral + fractional`。 |
| [`ModfF64`](#struct-modff64) | `struct` | `modf_f64` 的分解结果：`x == integral + fractional`。 |
| [`SincosF32`](#struct-sincosf32) | `struct` | `sincos_f32` 的联合计算结果。 |
| [`SincosF64`](#struct-sincosf64) | `struct` | `sincos_f64` 的联合计算结果。 |

### Constants

| Name | Summary |
| --- | --- |
| [`E_F32`](#e_f32) | 自然常数 e（`f32`）。 |
| [`E_F64`](#e_f64) | 自然常数 e（`f64`）。 |
| [`FRAC_1_PI_F32`](#frac_1_pi_f32) | 1 / π（`f32`）。 |
| [`FRAC_1_PI_F64`](#frac_1_pi_f64) | 1 / π（`f64`）。 |
| [`FRAC_1_SQRT_2_F32`](#frac_1_sqrt_2_f32) | 1 / √2（`f32`）。 |
| [`FRAC_1_SQRT_2_F64`](#frac_1_sqrt_2_f64) | 1 / √2（`f64`）。 |
| [`FRAC_2_PI_F32`](#frac_2_pi_f32) | 2 / π（`f32`）。 |
| [`FRAC_2_PI_F64`](#frac_2_pi_f64) | 2 / π（`f64`）。 |
| [`FRAC_2_SQRT_PI_F32`](#frac_2_sqrt_pi_f32) | 2 / √π（`f32`）。 |
| [`FRAC_2_SQRT_PI_F64`](#frac_2_sqrt_pi_f64) | 2 / √π（`f64`）。 |
| [`FRAC_PI_2_F32`](#frac_pi_2_f32) | π / 2（`f32`）。 |
| [`FRAC_PI_2_F64`](#frac_pi_2_f64) | π / 2（`f64`）。 |
| [`FRAC_PI_3_F32`](#frac_pi_3_f32) | π / 3（`f32`）。 |
| [`FRAC_PI_3_F64`](#frac_pi_3_f64) | π / 3（`f64`）。 |
| [`FRAC_PI_4_F32`](#frac_pi_4_f32) | π / 4（`f32`）。 |
| [`FRAC_PI_4_F64`](#frac_pi_4_f64) | π / 4（`f64`）。 |
| [`FRAC_PI_6_F32`](#frac_pi_6_f32) | π / 6（`f32`）。 |
| [`FRAC_PI_6_F64`](#frac_pi_6_f64) | π / 6（`f64`）。 |
| [`FRAC_PI_8_F32`](#frac_pi_8_f32) | π / 8（`f32`）。 |
| [`FRAC_PI_8_F64`](#frac_pi_8_f64) | π / 8（`f64`）。 |
| [`LN_10_F32`](#ln_10_f32) | ln(10)（`f32`）。 |
| [`LN_10_F64`](#ln_10_f64) | ln(10)（`f64`）。 |
| [`LN_2_F32`](#ln_2_f32) | ln(2)（`f32`）。 |
| [`LN_2_F64`](#ln_2_f64) | ln(2)（`f64`）。 |
| [`LOG10_2_F32`](#log10_2_f32) | log₁₀(2)（`f32`）。 |
| [`LOG10_2_F64`](#log10_2_f64) | log₁₀(2)（`f64`）。 |
| [`LOG10_E_F32`](#log10_e_f32) | log₁₀(e)（`f32`）。 |
| [`LOG10_E_F64`](#log10_e_f64) | log₁₀(e)（`f64`）。 |
| [`LOG2_10_F32`](#log2_10_f32) | log₂(10)（`f32`）。 |
| [`LOG2_10_F64`](#log2_10_f64) | log₂(10)（`f64`）。 |
| [`LOG2_E_F32`](#log2_e_f32) | log₂(e)（`f32`）。 |
| [`LOG2_E_F64`](#log2_e_f64) | log₂(e)（`f64`）。 |
| [`PHI_F32`](#phi_f32) | 黄金比例 φ = (1 + √5) / 2（`f32`）。 |
| [`PHI_F64`](#phi_f64) | 黄金比例 φ = (1 + √5) / 2（`f64`）。 |
| [`PI_F32`](#pi_f32) | 圆周率 π（`f32`）。 |
| [`PI_F64`](#pi_f64) | 圆周率 π（`f64`）。 |
| [`SQRT_2_F32`](#sqrt_2_f32) | √2（`f32`）。 |
| [`SQRT_2_F64`](#sqrt_2_f64) | √2（`f64`）。 |
| [`TAU_F32`](#tau_f32) | 2π（`f32`）。 |
| [`TAU_F64`](#tau_f64) | 2π（`f64`）。 |

### Functions

| Name | Summary |
| --- | --- |
| [`acos_f32`](#acos_f32) | 计算反余弦 `acos(x)`，返回 `[0, π]` 内的弧度；`\|x\| > 1.0` 返回 `NaN`。 |
| [`acos_f64`](#acos_f64) | 计算反余弦 `acos(x)`，返回 `[0, π]` 内的弧度；`\|x\| > 1.0` 返回 `NaN`。 |
| [`acosh_f32`](#acosh_f32) | 计算反双曲余弦 `acosh(x)`（`x < 1.0` 返回 `NaN`）。 |
| [`acosh_f64`](#acosh_f64) | 计算反双曲余弦 `acosh(x)`（`x < 1.0` 返回 `NaN`，`x == 1.0` 返回 `+0.0`）。 |
| [`approx_eq_f32`](#approx_eq_f32) | 判断 `a` 与 `b` 是否在绝对容差 `abs_tol` 或相对容差 `rel_tol` 内近似相等。 任一参数为 `NaN` 或容差为负时返回 `false`。 |
| [`approx_eq_f64`](#approx_eq_f64) | 判断 `a` 与 `b` 是否在绝对容差 `abs_tol` 或相对容差 `rel_tol` 内近似相等。 任一参数为 `NaN` 或容差为负时返回 `false`。 |
| [`asin_f32`](#asin_f32) | 计算反正弦 `asin(x)`，返回 `[-π/2, π/2]` 内的弧度；`\|x\| > 1.0` 返回 `NaN`。 |
| [`asin_f64`](#asin_f64) | 计算反正弦 `asin(x)`，返回 `[-π/2, π/2]` 内的弧度；`\|x\| > 1.0` 返回 `NaN`。 |
| [`asinh_f32`](#asinh_f32) | 计算反双曲正弦 `asinh(x)`。 |
| [`asinh_f64`](#asinh_f64) | 计算反双曲正弦 `asinh(x) = ln(x + √(x² + 1))`（保留 `±0.0` 符号，大值无平方上溢）。 |
| [`atan2_f32`](#atan2_f32) | 计算四象限反正切 `atan2(y, x)`，返回 `[-π, π]` 内的弧度。 |
| [`atan2_f64`](#atan2_f64) | 计算四象限反正切 `atan2(y, x)`，返回 `[-π, π]` 内的弧度，完整遵循 IEEE 754 边界规则。 |
| [`atan_f32`](#atan_f32) | 计算反正切 `atan(x)`，返回 `[-π/2, π/2]` 内的弧度。 |
| [`atan_f64`](#atan_f64) | 计算反正切 `atan(x)`，返回 `[-π/2, π/2]` 内的弧度（保留 `±0.0` 符号）。 |
| [`atanh_f32`](#atanh_f32) | 计算反双曲正切 `atanh(x)`（`\|x\| > 1.0` 返回 `NaN`，`x == ±1.0` 返回 `±Inf`）。 |
| [`atanh_f64`](#atanh_f64) | 计算反双曲正切 `atanh(x)`（`\|x\| > 1.0` 返回 `NaN`，`x == ±1.0` 返回 `±Inf`，保留 `±0.0` 符号）。 |
| [`cbrt_f32`](#cbrt_f32) | 计算 `x` 的立方根 `x^(1/3)`（保留 `±0.0` 与负号）。 |
| [`cbrt_f64`](#cbrt_f64) | 计算 `x` 的立方根 `x^(1/3)`（保留 `±0.0` 与负号，目标精度 ≤ 1 ULP）。 |
| [`ceil_f32`](#ceil_f32) | 向上取整，返回不小于 `x` 的最小整数（保留 `±0.0` 符号）。 |
| [`ceil_f64`](#ceil_f64) | 向上取整，返回不小于 `x` 的最小整数（保留 `±0.0` 符号）。 |
| [`checked_pow_i32`](#checked_pow_i32) | 计算 `base` 的 `exp` 次整数幂（`0^0 == Ok{ 1 }`）；溢出或下溢时返回 `ErrorKind::Overflow` / `Underflow`。 |
| [`checked_pow_i64`](#checked_pow_i64) | 计算 `base` 的 `exp` 次整数幂（`0^0 == Ok{ 1 }`）；溢出或下溢时返回 `ErrorKind::Overflow` / `Underflow`。 |
| [`checked_pow_isize`](#checked_pow_isize) | 计算 `base` 的 `exp` 次整数幂（`0^0 == Ok{ 1 }`）；溢出或下溢时返回 `ErrorKind::Overflow` / `Underflow`。 |
| [`checked_pow_u32`](#checked_pow_u32) | 计算 `base` 的 `exp` 次整数幂（`0^0 == Ok{ 1 }`）；溢出时返回 `ErrorKind::Overflow`。 |
| [`checked_pow_u64`](#checked_pow_u64) | 计算 `base` 的 `exp` 次整数幂（`0^0 == Ok{ 1 }`）；溢出时返回 `ErrorKind::Overflow`。 |
| [`checked_pow_usize`](#checked_pow_usize) | 计算 `base` 的 `exp` 次整数幂（`0^0 == Ok{ 1 }`）；溢出时返回 `ErrorKind::Overflow`。 |
| [`cos_f32`](#cos_f32) | 计算余弦 `cos(x)`（`x` 为弧度）。 |
| [`cos_f64`](#cos_f64) | 计算余弦 `cos(x)`（`x` 为弧度，任意有限大值均经 Payne-Hanek 精确归约）。 |
| [`cosh_f32`](#cosh_f32) | 计算双曲余弦 `cosh(x)`。 |
| [`cosh_f64`](#cosh_f64) | 计算双曲余弦 `cosh(x) = (e^x + e^-x) / 2`（临界区无中间上溢）。 |
| [`cospi_f32`](#cospi_f32) | 计算精确半周期余弦 `cos(π * x)`（对任意半整数严格返回 `+0.0`）。 |
| [`cospi_f64`](#cospi_f64) | 计算精确半周期余弦 `cos(π * x)`（对任意半整数 `n + 0.5` 严格返回 `+0.0`，无 π 截断误差）。 |
| [`div_ceil_u32`](#div_ceil_u32) | 计算 `⌈lhs / rhs⌉`（全值域无加法溢出）。 |
| [`div_ceil_u64`](#div_ceil_u64) | 计算 `⌈lhs / rhs⌉`（全值域无加法溢出）。 |
| [`div_ceil_usize`](#div_ceil_usize) | 计算 `⌈lhs / rhs⌉`（全值域无加法溢出）。 |
| [`div_euclid_i32`](#div_euclid_i32) | 计算有符号整数的欧几里得商 `q`，满足 `lhs == q * rhs + r` 且 `0 <= r < \|rhs\|`。 |
| [`div_euclid_i64`](#div_euclid_i64) | 计算有符号整数的欧几里得商 `q`，满足 `lhs == q * rhs + r` 且 `0 <= r < \|rhs\|`。 |
| [`div_euclid_isize`](#div_euclid_isize) | 计算有符号整数的欧几里得商 `q`，满足 `lhs == q * rhs + r` 且 `0 <= r < \|rhs\|`。 |
| [`div_floor_i32`](#div_floor_i32) | 计算有符号整数的向下取整除法 `⌊lhs / rhs⌋`（向负无穷取整）。 |
| [`div_floor_i64`](#div_floor_i64) | 计算有符号整数的向下取整除法 `⌊lhs / rhs⌋`（向负无穷取整）。 |
| [`div_floor_isize`](#div_floor_isize) | 计算有符号整数的向下取整除法 `⌊lhs / rhs⌋`（向负无穷取整）。 |
| [`erf_f32`](#erf_f32) | 计算高斯误差函数 `erf(x)`。 |
| [`erf_f64`](#erf_f64) | 计算高斯误差函数 `erf(x) = (2/√π) ∫₀ˣ e^(-t²) dt`（保留 `±0.0` 符号）。 |
| [`erfc_f32`](#erfc_f32) | 计算互补误差函数 `erfc(x) = 1 - erf(x)`。 |
| [`erfc_f64`](#erfc_f64) | 计算互补误差函数 `erfc(x) = 1 - erf(x)`，在正大值区域避免相消并精确覆盖次正规区间。 |
| [`exp10_f32`](#exp10_f32) | 计算以 10 为底的指数 `10^x`。 |
| [`exp10_f64`](#exp10_f64) | 计算以 10 为底的指数 `10^x`（对 `0..=22` 整数幂为 0 ULP 精确值）。 |
| [`exp2_f32`](#exp2_f32) | 计算以 2 为底的指数 `2^x`（对整数幂为 0 ULP 精确值）。 |
| [`exp2_f64`](#exp2_f64) | 计算以 2 为底的指数 `2^x`（对整数幂为 0 ULP 精确值）。 |
| [`exp_f32`](#exp_f32) | 计算自然指数 `e^x`。 |
| [`exp_f64`](#exp_f64) | 计算自然指数 `e^x`。 |
| [`expm1_f32`](#expm1_f32) | 精确计算 `e^x - 1`，在 `x` 接近 0 时避免有效数字相消。 |
| [`expm1_f64`](#expm1_f64) | 精确计算 `e^x - 1`，在 `x` 接近 0 时避免有效数字相消。 |
| [`floor_f32`](#floor_f32) | 向下取整，返回不大于 `x` 的最大整数（保留 `±0.0` 符号）。 |
| [`floor_f64`](#floor_f64) | 向下取整，返回不大于 `x` 的最大整数（保留 `±0.0` 符号）。 |
| [`fma_f32`](#fma_f32) | 精确计算融合乘加 `a * b + c`（单次 IEEE 754 舍入，0 ULP 误差）。 |
| [`fma_f64`](#fma_f64) | 精确计算融合乘加 `a * b + c`（单次 IEEE 754 舍入，0 ULP 误差）。 |
| [`fmod_f32`](#fmod_f32) | 精确计算浮点截断余数 `x - trunc(x / y) * y`（0 ULP，结果与 `x` 同号）。 当 `x` 为 `±Inf`、`y` 为 `±0.0` 或任一参数为 `NaN` 时返回 `NaN`。 |
| [`fmod_f64`](#fmod_f64) | 精确计算浮点截断余数 `x - trunc(x / y) * y`（0 ULP，结果与 `x` 同号）。 当 `x` 为 `±Inf`、`y` 为 `±0.0` 或任一参数为 `NaN` 时返回 `NaN`。 |
| [`fract_f32`](#fract_f32) | 返回 `x` 的小数部分 `x - trunc_f32(x)`（与 `x` 同号；`±Inf` 与 `NaN` 返回 `NaN`）。 |
| [`fract_f64`](#fract_f64) | 返回 `x` 的小数部分 `x - trunc_f64(x)`（与 `x` 同号；`±Inf` 与 `NaN` 返回 `NaN`）。 |
| [`frexp_f32`](#frexp_f32) | 将 `x` 分解为规格化尾数 `m`（`0.5 <= \|m\| < 1.0`）与 2 的整数指数 `e`，满足 `x == m * 2^e`。 对 `±0.0`、`±Inf`、`NaN` 返回 `{ mantissa = x, exponent = 0 }`。 |
| [`frexp_f64`](#frexp_f64) | 将 `x` 分解为规格化尾数 `m`（`0.5 <= \|m\| < 1.0`）与 2 的整数指数 `e`，满足 `x == m * 2^e`。 对 `±0.0`、`±Inf`、`NaN` 返回 `{ mantissa = x, exponent = 0 }`。 |
| [`gcd_u32`](#gcd_u32) | 计算 `a` 与 `b` 的最大公约数（`gcd(0, n) == n`，`gcd(0, 0) == 0`）。 |
| [`gcd_u64`](#gcd_u64) | 计算 `a` 与 `b` 的最大公约数（`gcd(0, n) == n`，`gcd(0, 0) == 0`）。 |
| [`gcd_usize`](#gcd_usize) | 计算 `a` 与 `b` 的最大公约数（`gcd(0, n) == n`，`gcd(0, 0) == 0`）。 |
| [`hypot3_f32`](#hypot3_f32) | 计算三维欧几里得范数 `√(x² + y² + z²)`，避免中间平方上溢与下溢。 任一参数为 `±Inf` 时返回 `+Inf`（即使其余参数为 `NaN`）。 |
| [`hypot3_f64`](#hypot3_f64) | 计算三维欧几里得范数 `√(x² + y² + z²)`，避免中间平方上溢与下溢。 任一参数为 `±Inf` 时返回 `+Inf`（即使其余参数为 `NaN`）。 |
| [`hypot_f32`](#hypot_f32) | 计算欧几里得斜边长 `√(x² + y²)`，避免中间平方上溢与下溢。 遵循 IEEE 754 约定：任一参数为 `±Inf` 时返回 `+Inf`（即使另一参数为 `NaN`）。 |
| [`hypot_f64`](#hypot_f64) | 计算欧几里得斜边长 `√(x² + y²)`，避免中间平方上溢与下溢。 遵循 IEEE 754 约定：任一参数为 `±Inf` 时返回 `+Inf`（即使另一参数为 `NaN`）。 |
| [`ilog10_u32`](#ilog10_u32) | 返回 `⌊log₁₀(n)⌋`；当 `n == 0` 时返回 `ErrorKind::InvalidArgument`。 |
| [`ilog10_u64`](#ilog10_u64) | 返回 `⌊log₁₀(n)⌋`；当 `n == 0` 时返回 `ErrorKind::InvalidArgument`。 |
| [`ilog10_usize`](#ilog10_usize) | 返回 `⌊log₁₀(n)⌋`；当 `n == 0` 时返回 `ErrorKind::InvalidArgument`。 |
| [`ilog2_u32`](#ilog2_u32) | 返回 `⌊log₂(n)⌋`；当 `n == 0` 时返回 `ErrorKind::InvalidArgument`。 |
| [`ilog2_u64`](#ilog2_u64) | 返回 `⌊log₂(n)⌋`；当 `n == 0` 时返回 `ErrorKind::InvalidArgument`。 |
| [`ilog2_usize`](#ilog2_usize) | 返回 `⌊log₂(n)⌋`；当 `n == 0` 时返回 `ErrorKind::InvalidArgument`。 |
| [`ilog_u32`](#ilog_u32) | 返回 `⌊log_base(n)⌋`；当 `n == 0` 或 `base < 2` 时返回 `ErrorKind::InvalidArgument`。 |
| [`ilog_u64`](#ilog_u64) | 返回 `⌊log_base(n)⌋`；当 `n == 0` 或 `base < 2` 时返回 `ErrorKind::InvalidArgument`。 |
| [`ilog_usize`](#ilog_usize) | 返回 `⌊log_base(n)⌋`；当 `n == 0` 或 `base < 2` 时返回 `ErrorKind::InvalidArgument`。 |
| [`ilogb_f32`](#ilogb_f32) | 返回有限非零 `x` 的无偏二进制指数 `⌊log₂(\|x\|)⌋`（含次正规数）； 当 `x` 为 `±0.0`、`±Inf` 或 `NaN` 时返回 `ErrorKind::InvalidArgument`。 |
| [`ilogb_f64`](#ilogb_f64) | 返回有限非零 `x` 的无偏二进制指数 `⌊log₂(\|x\|)⌋`（含次正规数）； 当 `x` 为 `±0.0`、`±Inf` 或 `NaN` 时返回 `ErrorKind::InvalidArgument`。 |
| [`isqrt_u32`](#isqrt_u32) | 返回不大于 √`n` 的最大整数（精确整数平方根，全值域无溢出）。 |
| [`isqrt_u64`](#isqrt_u64) | 返回不大于 √`n` 的最大整数（精确整数平方根，全值域无溢出）。 |
| [`isqrt_usize`](#isqrt_usize) | 返回不大于 √`n` 的最大整数（精确整数平方根，全值域无溢出）。 |
| [`lcm_u32`](#lcm_u32) | 计算 `a` 与 `b` 的最小公倍数；任一参数为 `0` 时返回 `Ok{ 0 }`，结果溢出时返回 `ErrorKind::Overflow`。 |
| [`lcm_u64`](#lcm_u64) | 计算 `a` 与 `b` 的最小公倍数；任一参数为 `0` 时返回 `Ok{ 0 }`，结果溢出时返回 `ErrorKind::Overflow`。 |
| [`lcm_usize`](#lcm_usize) | 计算 `a` 与 `b` 的最小公倍数；任一参数为 `0` 时返回 `Ok{ 0 }`，结果溢出时返回 `ErrorKind::Overflow`。 |
| [`ldexp_f32`](#ldexp_f32) | 精确计算 `x * 2^exp`（等价于 IEEE 754 `scalbnf`，无中间次正规双重舍入）。 |
| [`ldexp_f64`](#ldexp_f64) | 精确计算 `x * 2^exp`（等价于 IEEE 754 `scalbn`，无中间次正规双重舍入）。 |
| [`lerp_f32`](#lerp_f32) | 线性插值 `a + t * (b - a)`，保证端点精确（`t == 0` 返回 `a`，`t == 1` 返回 `b`）与单调性。 |
| [`lerp_f64`](#lerp_f64) | 线性插值 `a + t * (b - a)`，保证端点精确（`t == 0` 返回 `a`，`t == 1` 返回 `b`）与单调性。 |
| [`lgamma_f32`](#lgamma_f32) | 计算对数伽马函数 `ln(\|Γ(x)\|)` 及 `Γ(x)` 的符号。 |
| [`lgamma_f64`](#lgamma_f64) | 计算对数伽马函数 `ln(\|Γ(x)\|)` 及 `Γ(x)` 的符号（`±0.0` 与负整数处返回 `+Inf`）。 |
| [`ln_f32`](#ln_f32) | 计算自然对数 `ln(x)`（`x == 0` 返回 `-Inf`，`x < 0` 返回 `NaN`）。 |
| [`ln_f64`](#ln_f64) | 计算自然对数 `ln(x)`（`x == 0` 返回 `-Inf`，`x < 0` 返回 `NaN`）。 |
| [`log10_f32`](#log10_f32) | 计算以 10 为底的对数 `log₁₀(x)`。 |
| [`log10_f64`](#log10_f64) | 计算以 10 为底的对数 `log₁₀(x)`。 |
| [`log1p_f32`](#log1p_f32) | 精确计算 `ln(1 + x)`，在 `x` 接近 0 时避免有效数字相消。 |
| [`log1p_f64`](#log1p_f64) | 精确计算 `ln(1 + x)`，在 `x` 接近 0 时避免有效数字相消。 |
| [`log2_f32`](#log2_f32) | 计算以 2 为底的对数 `log₂(x)`（对 2 的精确整数次幂为 0 ULP）。 |
| [`log2_f64`](#log2_f64) | 计算以 2 为底的对数 `log₂(x)`（对 2 的精确整数次幂为 0 ULP）。 |
| [`log_f32`](#log_f32) | 计算以 `base` 为底的对数 `log_base(x)`；当 `base <= 0` 或 `base == 1` 时返回 `NaN`。 |
| [`log_f64`](#log_f64) | 计算以 `base` 为底的对数 `log_base(x)`；当 `base <= 0` 或 `base == 1` 时返回 `NaN`。 |
| [`midpoint_f32`](#midpoint_f32) | 无溢出、无次正规下溢地计算 `a` 与 `b` 的浮点中点 `(a + b) / 2`。 |
| [`midpoint_f64`](#midpoint_f64) | 无溢出、无次正规下溢地计算 `a` 与 `b` 的浮点中点 `(a + b) / 2`。 |
| [`midpoint_i32`](#midpoint_i32) | 无溢出计算有符号整数 `a` 与 `b` 的中点（当 `a + b` 为奇数时向 `a` 方向取整）。 |
| [`midpoint_i64`](#midpoint_i64) | 无溢出计算有符号整数 `a` 与 `b` 的中点（当 `a + b` 为奇数时向 `a` 方向取整）。 |
| [`midpoint_isize`](#midpoint_isize) | 无溢出计算有符号整数 `a` 与 `b` 的中点（当 `a + b` 为奇数时向 `a` 方向取整）。 |
| [`midpoint_u32`](#midpoint_u32) | 无溢出计算 `a` 与 `b` 的中点（当 `a + b` 为奇数时向 `a` 方向取整）。 |
| [`midpoint_u64`](#midpoint_u64) | 无溢出计算 `a` 与 `b` 的中点（当 `a + b` 为奇数时向 `a` 方向取整）。 |
| [`midpoint_usize`](#midpoint_usize) | 无溢出计算 `a` 与 `b` 的中点（当 `a + b` 为奇数时向 `a` 方向取整）。 |
| [`modf_f32`](#modf_f32) | 将 `x` 拆分为整数部分与小数部分，两者均保留 `x` 的符号。 对 `±Inf` 返回 `{ integral = x, fractional = ±0.0 }`；对 `NaN` 返回 `{ NaN, NaN }`。 |
| [`modf_f64`](#modf_f64) | 将 `x` 拆分为整数部分与小数部分，两者均保留 `x` 的符号。 对 `±Inf` 返回 `{ integral = x, fractional = ±0.0 }`；对 `NaN` 返回 `{ NaN, NaN }`。 |
| [`mul_add_f32`](#mul_add_f32) | 宽松乘加 `a * b + c`：目标支持硬件 FMA 时发射融合乘加，否则退化为 `a * b + c`（零 `libm`）。 |
| [`mul_add_f64`](#mul_add_f64) | 宽松乘加 `a * b + c`：目标支持硬件 FMA 时发射融合乘加，否则退化为 `a * b + c`（零 `libm`）。 |
| [`next_after_f32`](#next_after_f32) | 返回从 `from` 朝 `to` 方向的下一个可表示 `f32` 浮点数（0 ULP）。 |
| [`next_after_f64`](#next_after_f64) | 返回从 `from` 朝 `to` 方向的下一个可表示 `f64` 浮点数（0 ULP）。 |
| [`next_down_f32`](#next_down_f32) | 返回严格小于 `x` 的最大可表示 `f32` 浮点数（IEEE 754 `nextDown`；`-Inf` 返回 `-Inf`，`NaN` 返回 `NaN`）。 |
| [`next_down_f64`](#next_down_f64) | 返回严格小于 `x` 的最大可表示 `f64` 浮点数（IEEE 754 `nextDown`；`-Inf` 返回 `-Inf`，`NaN` 返回 `NaN`）。 |
| [`next_up_f32`](#next_up_f32) | 返回严格大于 `x` 的最小可表示 `f32` 浮点数（IEEE 754 `nextUp`；`+Inf` 返回 `+Inf`，`NaN` 返回 `NaN`）。 |
| [`next_up_f64`](#next_up_f64) | 返回严格大于 `x` 的最小可表示 `f64` 浮点数（IEEE 754 `nextUp`；`+Inf` 返回 `+Inf`，`NaN` 返回 `NaN`）。 |
| [`pow_f32`](#pow_f32) | 计算一般实数幂 `x^y`，完整遵循 IEEE 754 边界规则。 |
| [`pow_f64`](#pow_f64) | 计算一般实数幂 `x^y`，完整遵循 IEEE 754 边界规则，目标精度 ≤ 1 ULP。 |
| [`powi_f32`](#powi_f32) | 计算浮点数的整数次幂 `base^exp`（`base^0 == 1.0`，支持负指数与 `i32::MIN`）。 |
| [`powi_f64`](#powi_f64) | 计算浮点数的整数次幂 `base^exp`（`base^0 == 1.0`，支持负指数与 `i32::MIN`）。 |
| [`rem_euclid_f32`](#rem_euclid_f32) | 计算浮点欧几里得非负余数，对有限非零 `y` 保证结果非负（`0.0 <= r <= \|y\|`）。 |
| [`rem_euclid_f64`](#rem_euclid_f64) | 计算浮点欧几里得非负余数，对有限非零 `y` 保证结果非负（`0.0 <= r <= \|y\|`）。 |
| [`rem_euclid_i32`](#rem_euclid_i32) | 计算有符号整数的欧几里得非负余数 `r`，满足 `0 <= r < \|rhs\|`（`rhs == i32::MIN` 亦无溢出）。 |
| [`rem_euclid_i64`](#rem_euclid_i64) | 计算有符号整数的欧几里得非负余数 `r`，满足 `0 <= r < \|rhs\|`（`rhs == i64::MIN` 亦无溢出）。 |
| [`rem_euclid_isize`](#rem_euclid_isize) | 计算有符号整数的欧几里得非负余数 `r`，满足 `0 <= r < \|rhs\|`（`rhs == isize::MIN` 亦无溢出）。 |
| [`remainder_f32`](#remainder_f32) | 精确计算 IEEE 754 余数 `x - n * y`，其中 `n` 为最接近 `x / y` 的整数（中点取偶数，0 ULP）。 |
| [`remainder_f64`](#remainder_f64) | 精确计算 IEEE 754 余数 `x - n * y`，其中 `n` 为最接近 `x / y` 的整数（中点取偶数，0 ULP）。 |
| [`round_even_f32`](#round_even_f32) | 舍入到最近整数，中点值（`.5`）向最近偶数舍入（IEEE 754 银行家舍入）。 |
| [`round_even_f64`](#round_even_f64) | 舍入到最近整数，中点值（`.5`）向最近偶数舍入（IEEE 754 银行家舍入）。 |
| [`round_f32`](#round_f32) | 四舍五入到最近整数，中点值（`.5`）远离零方向舍入（保留 `±0.0` 符号）。 |
| [`round_f64`](#round_f64) | 四舍五入到最近整数，中点值（`.5`）远离零方向舍入（保留 `±0.0` 符号）。 |
| [`signum_f32`](#signum_f32) | 返回 `x` 的符号值：非负（含 `+0.0`）返回 `+1.0`，负（含 `-0.0`）返回 `-1.0`，`NaN` 返回 `NaN`。 |
| [`signum_f64`](#signum_f64) | 返回 `x` 的符号值：非负（含 `+0.0`）返回 `+1.0`，负（含 `-0.0`）返回 `-1.0`，`NaN` 返回 `NaN`。 |
| [`signum_i32`](#signum_i32) | 返回有符号整数 `x` 的符号值（负返回 `-1`，零返回 `0`，正返回 `1`）。 |
| [`signum_i64`](#signum_i64) | 返回有符号整数 `x` 的符号值（负返回 `-1`，零返回 `0`，正返回 `1`）。 |
| [`signum_isize`](#signum_isize) | 返回有符号整数 `x` 的符号值（负返回 `-1`，零返回 `0`，正返回 `1`）。 |
| [`sin_f32`](#sin_f32) | 计算正弦 `sin(x)`（`x` 为弧度）。 |
| [`sin_f64`](#sin_f64) | 计算正弦 `sin(x)`（`x` 为弧度，任意有限大值均经 Payne-Hanek 精确归约）。 |
| [`sincos_f32`](#sincos_f32) | 一次归约同时计算 `sin(x)` 与 `cos(x)`（`x` 为弧度）。 |
| [`sincos_f64`](#sincos_f64) | 一次归约同时计算 `sin(x)` 与 `cos(x)`（`x` 为弧度）。 |
| [`sinh_f32`](#sinh_f32) | 计算双曲正弦 `sinh(x)`。 |
| [`sinh_f64`](#sinh_f64) | 计算双曲正弦 `sinh(x) = (e^x - e^-x) / 2`（保留 `±0.0` 符号，临界区无中间上溢）。 |
| [`sinpi_f32`](#sinpi_f32) | 计算精确半周期正弦 `sin(π * x)`（对任意整数严格返回 `±0.0`）。 |
| [`sinpi_f64`](#sinpi_f64) | 计算精确半周期正弦 `sin(π * x)`（对任意整数 `n` 严格返回与 `n` 同号的 `±0.0`，无 π 截断误差）。 |
| [`sqrt_f32`](#sqrt_f32) | 计算 `x` 的平方根（转发至 `Intrinsics::sqrt_f32`，遵循 IEEE 754 0.5 ULP 精确舍入）。 |
| [`sqrt_f64`](#sqrt_f64) | 计算 `x` 的平方根（转发至 `Intrinsics::sqrt_f64`，遵循 IEEE 754 0.5 ULP 精确舍入）。 |
| [`tan_f32`](#tan_f32) | 计算正切 `tan(x)`（`x` 为弧度）。 |
| [`tan_f64`](#tan_f64) | 计算正切 `tan(x)`（`x` 为弧度）。 |
| [`tanh_f32`](#tanh_f32) | 计算双曲正切 `tanh(x)`。 |
| [`tanh_f64`](#tanh_f64) | 计算双曲正切 `tanh(x) = sinh(x) / cosh(x)`（保留 `±0.0` 符号）。 |
| [`tgamma_f32`](#tgamma_f32) | 计算伽马函数 `Γ(x)`。 |
| [`tgamma_f64`](#tgamma_f64) | 计算伽马函数 `Γ(x)`（正整数 `1..=23` 给出精确阶乘 `(n-1)!`，负整数与 `-Inf` 返回 `NaN`）。 |
| [`to_degrees_f32`](#to_degrees_f32) | 将弧度 `rad` 转换为角度（`rad * 180 / π`）。 |
| [`to_degrees_f64`](#to_degrees_f64) | 将弧度 `rad` 转换为角度（`rad * 180 / π`）。 |
| [`to_radians_f32`](#to_radians_f32) | 将角度 `deg` 转换为弧度（`deg * π / 180`）。 |
| [`to_radians_f64`](#to_radians_f64) | 将角度 `deg` 转换为弧度（`deg * π / 180`）。 |
| [`trunc_f32`](#trunc_f32) | 向零截断 `x` 的小数部分，返回整数部分（保留 `±0.0` 符号）。 |
| [`trunc_f64`](#trunc_f64) | 向零截断 `x` 的小数部分，返回整数部分（保留 `±0.0` 符号）。 |

## Types

### `struct FrexpF32`

```ae
@public
struct FrexpF32 {
    mantissa: f32,
    exponent: i32,
}
```

`frexp_f32` 的分解结果：`x == mantissa * 2^exponent`。

#### Fields
- `mantissa`: 规格化尾数，对有限非零值满足 `0.5 <= |mantissa| < 1.0`。
- `exponent`: 2 的整数次幂指数。

### `struct FrexpF64`

```ae
@public
struct FrexpF64 {
    mantissa: f64,
    exponent: i32,
}
```

`frexp_f64` 的分解结果：`x == mantissa * 2^exponent`。

#### Fields
- `mantissa`: 规格化尾数，对有限非零值满足 `0.5 <= |mantissa| < 1.0`。
- `exponent`: 2 的整数次幂指数。

### `struct LgammaF32`

```ae
@public
struct LgammaF32 {
    value: f32,
    sign: i32,
}
```

`lgamma_f32` 的结果：包含 `ln(|Γ(x)|)` 与 `Γ(x)` 的符号（线程安全，无全局 `signgam`）。

#### Fields
- `value`: `ln(|Γ(x)|)`。
- `sign`: `Γ(x)` 的符号（`+1` 或 `-1`）。

### `struct LgammaF64`

```ae
@public
struct LgammaF64 {
    value: f64,
    sign: i32,
}
```

`lgamma_f64` 的结果：包含 `ln(|Γ(x)|)` 与 `Γ(x)` 的符号（线程安全，无全局 `signgam`）。

#### Fields
- `value`: `ln(|Γ(x)|)`。
- `sign`: `Γ(x)` 的符号（`+1` 或 `-1`）。

### `struct ModfF32`

```ae
@public
struct ModfF32 {
    integral: f32,
    fractional: f32,
}
```

`modf_f32` 的分解结果：`x == integral + fractional`。

#### Fields
- `integral`: 与 `x` 同号的整数部分。
- `fractional`: 与 `x` 同号的小数部分（`|fractional| < 1.0`）。

### `struct ModfF64`

```ae
@public
struct ModfF64 {
    integral: f64,
    fractional: f64,
}
```

`modf_f64` 的分解结果：`x == integral + fractional`。

#### Fields
- `integral`: 与 `x` 同号的整数部分。
- `fractional`: 与 `x` 同号的小数部分（`|fractional| < 1.0`）。

### `struct SincosF32`

```ae
@public
struct SincosF32 {
    sin: f32,
    cos: f32,
}
```

`sincos_f32` 的联合计算结果。

#### Fields
- `sin`: 正弦值 `sin(x)`。
- `cos`: 余弦值 `cos(x)`。

### `struct SincosF64`

```ae
@public
struct SincosF64 {
    sin: f64,
    cos: f64,
}
```

`sincos_f64` 的联合计算结果。

#### Fields
- `sin`: 正弦值 `sin(x)`。
- `cos`: 余弦值 `cos(x)`。

## Constants

### `E_F32`

```ae
@public
let E_F32: f32 = @bitcast(f32, 0x402D_F854_u32);
```

自然常数 e（`f32`）。

### `E_F64`

```ae
@public
let E_F64: f64 = @bitcast(f64, 0x4005_BF0A_8B14_5769_u64);
```

自然常数 e（`f64`）。

### `FRAC_1_PI_F32`

```ae
@public
let FRAC_1_PI_F32: f32 = @bitcast(f32, 0x3EA2_F983_u32);
```

1 / π（`f32`）。

### `FRAC_1_PI_F64`

```ae
@public
let FRAC_1_PI_F64: f64 = @bitcast(f64, 0x3FD4_5F30_6DC9_C883_u64);
```

1 / π（`f64`）。

### `FRAC_1_SQRT_2_F32`

```ae
@public
let FRAC_1_SQRT_2_F32: f32 = @bitcast(f32, 0x3F35_04F3_u32);
```

1 / √2（`f32`）。

### `FRAC_1_SQRT_2_F64`

```ae
@public
let FRAC_1_SQRT_2_F64: f64 = @bitcast(f64, 0x3FE6_A09E_667F_3BCD_u64);
```

1 / √2（`f64`）。

### `FRAC_2_PI_F32`

```ae
@public
let FRAC_2_PI_F32: f32 = @bitcast(f32, 0x3F22_F983_u32);
```

2 / π（`f32`）。

### `FRAC_2_PI_F64`

```ae
@public
let FRAC_2_PI_F64: f64 = @bitcast(f64, 0x3FE4_5F30_6DC9_C883_u64);
```

2 / π（`f64`）。

### `FRAC_2_SQRT_PI_F32`

```ae
@public
let FRAC_2_SQRT_PI_F32: f32 = @bitcast(f32, 0x3F90_6EBB_u32);
```

2 / √π（`f32`）。

### `FRAC_2_SQRT_PI_F64`

```ae
@public
let FRAC_2_SQRT_PI_F64: f64 = @bitcast(f64, 0x3FF2_0DD7_5042_9B6D_u64);
```

2 / √π（`f64`）。

### `FRAC_PI_2_F32`

```ae
@public
let FRAC_PI_2_F32: f32 = @bitcast(f32, 0x3FC9_0FDB_u32);
```

π / 2（`f32`）。

### `FRAC_PI_2_F64`

```ae
@public
let FRAC_PI_2_F64: f64 = @bitcast(f64, 0x3FF9_21FB_5444_2D18_u64);
```

π / 2（`f64`）。

### `FRAC_PI_3_F32`

```ae
@public
let FRAC_PI_3_F32: f32 = @bitcast(f32, 0x3F86_0A92_u32);
```

π / 3（`f32`）。

### `FRAC_PI_3_F64`

```ae
@public
let FRAC_PI_3_F64: f64 = @bitcast(f64, 0x3FF0_C152_382D_7366_u64);
```

π / 3（`f64`）。

### `FRAC_PI_4_F32`

```ae
@public
let FRAC_PI_4_F32: f32 = @bitcast(f32, 0x3F49_0FDB_u32);
```

π / 4（`f32`）。

### `FRAC_PI_4_F64`

```ae
@public
let FRAC_PI_4_F64: f64 = @bitcast(f64, 0x3FE9_21FB_5444_2D18_u64);
```

π / 4（`f64`）。

### `FRAC_PI_6_F32`

```ae
@public
let FRAC_PI_6_F32: f32 = @bitcast(f32, 0x3F06_0A92_u32);
```

π / 6（`f32`）。

### `FRAC_PI_6_F64`

```ae
@public
let FRAC_PI_6_F64: f64 = @bitcast(f64, 0x3FE0_C152_382D_7366_u64);
```

π / 6（`f64`）。

### `FRAC_PI_8_F32`

```ae
@public
let FRAC_PI_8_F32: f32 = @bitcast(f32, 0x3EC9_0FDB_u32);
```

π / 8（`f32`）。

### `FRAC_PI_8_F64`

```ae
@public
let FRAC_PI_8_F64: f64 = @bitcast(f64, 0x3FD9_21FB_5444_2D18_u64);
```

π / 8（`f64`）。

### `LN_10_F32`

```ae
@public
let LN_10_F32: f32 = @bitcast(f32, 0x4013_5D8E_u32);
```

ln(10)（`f32`）。

### `LN_10_F64`

```ae
@public
let LN_10_F64: f64 = @bitcast(f64, 0x4002_6BB1_BBB5_5516_u64);
```

ln(10)（`f64`）。

### `LN_2_F32`

```ae
@public
let LN_2_F32: f32 = @bitcast(f32, 0x3F31_7218_u32);
```

ln(2)（`f32`）。

### `LN_2_F64`

```ae
@public
let LN_2_F64: f64 = @bitcast(f64, 0x3FE6_2E42_FEFA_39EF_u64);
```

ln(2)（`f64`）。

### `LOG10_2_F32`

```ae
@public
let LOG10_2_F32: f32 = @bitcast(f32, 0x3E9A_209B_u32);
```

log₁₀(2)（`f32`）。

### `LOG10_2_F64`

```ae
@public
let LOG10_2_F64: f64 = @bitcast(f64, 0x3FD3_4413_509F_79FF_u64);
```

log₁₀(2)（`f64`）。

### `LOG10_E_F32`

```ae
@public
let LOG10_E_F32: f32 = @bitcast(f32, 0x3EDE_5BD9_u32);
```

log₁₀(e)（`f32`）。

### `LOG10_E_F64`

```ae
@public
let LOG10_E_F64: f64 = @bitcast(f64, 0x3FDB_CB7B_1526_E50E_u64);
```

log₁₀(e)（`f64`）。

### `LOG2_10_F32`

```ae
@public
let LOG2_10_F32: f32 = @bitcast(f32, 0x4054_9A78_u32);
```

log₂(10)（`f32`）。

### `LOG2_10_F64`

```ae
@public
let LOG2_10_F64: f64 = @bitcast(f64, 0x400A_934F_0979_A371_u64);
```

log₂(10)（`f64`）。

### `LOG2_E_F32`

```ae
@public
let LOG2_E_F32: f32 = @bitcast(f32, 0x3FB8_AA3B_u32);
```

log₂(e)（`f32`）。

### `LOG2_E_F64`

```ae
@public
let LOG2_E_F64: f64 = @bitcast(f64, 0x3FF7_1547_652B_82FE_u64);
```

log₂(e)（`f64`）。

### `PHI_F32`

```ae
@public
let PHI_F32: f32 = @bitcast(f32, 0x3FCF_1BBD_u32);
```

黄金比例 φ = (1 + √5) / 2（`f32`）。

### `PHI_F64`

```ae
@public
let PHI_F64: f64 = @bitcast(f64, 0x3FF9_E377_9B97_F4A8_u64);
```

黄金比例 φ = (1 + √5) / 2（`f64`）。

### `PI_F32`

```ae
@public
let PI_F32: f32 = @bitcast(f32, 0x4049_0FDB_u32);
```

圆周率 π（`f32`）。

### `PI_F64`

```ae
@public
let PI_F64: f64 = @bitcast(f64, 0x4009_21FB_5444_2D18_u64);
```

圆周率 π（`f64`）。

### `SQRT_2_F32`

```ae
@public
let SQRT_2_F32: f32 = @bitcast(f32, 0x3FB5_04F3_u32);
```

√2（`f32`）。

### `SQRT_2_F64`

```ae
@public
let SQRT_2_F64: f64 = @bitcast(f64, 0x3FF6_A09E_667F_3BCD_u64);
```

√2（`f64`）。

### `TAU_F32`

```ae
@public
let TAU_F32: f32 = @bitcast(f32, 0x40C9_0FDB_u32);
```

2π（`f32`）。

### `TAU_F64`

```ae
@public
let TAU_F64: f64 = @bitcast(f64, 0x4019_21FB_5444_2D18_u64);
```

2π（`f64`）。

## Functions

### `acos_f32`

```ae
@public
func acos_f32(x: f32): f32
```

计算反余弦 `acos(x)`，返回 `[0, π]` 内的弧度；`|x| > 1.0` 返回 `NaN`。

### `acos_f64`

```ae
@public
func acos_f64(x: f64): f64
```

计算反余弦 `acos(x)`，返回 `[0, π]` 内的弧度；`|x| > 1.0` 返回 `NaN`。

### `acosh_f32`

```ae
@public
func acosh_f32(x: f32): f32
```

计算反双曲余弦 `acosh(x)`（`x < 1.0` 返回 `NaN`）。

### `acosh_f64`

```ae
@public
func acosh_f64(x: f64): f64
```

计算反双曲余弦 `acosh(x)`（`x < 1.0` 返回 `NaN`，`x == 1.0` 返回 `+0.0`）。

### `approx_eq_f32`

```ae
@public
func approx_eq_f32(a: f32, b: f32, abs_tol: f32, rel_tol: f32): bool
```

判断 `a` 与 `b` 是否在绝对容差 `abs_tol` 或相对容差 `rel_tol` 内近似相等。
任一参数为 `NaN` 或容差为负时返回 `false`。

### `approx_eq_f64`

```ae
@public
func approx_eq_f64(a: f64, b: f64, abs_tol: f64, rel_tol: f64): bool
```

判断 `a` 与 `b` 是否在绝对容差 `abs_tol` 或相对容差 `rel_tol` 内近似相等。
任一参数为 `NaN` 或容差为负时返回 `false`。

### `asin_f32`

```ae
@public
func asin_f32(x: f32): f32
```

计算反正弦 `asin(x)`，返回 `[-π/2, π/2]` 内的弧度；`|x| > 1.0` 返回 `NaN`。

### `asin_f64`

```ae
@public
func asin_f64(x: f64): f64
```

计算反正弦 `asin(x)`，返回 `[-π/2, π/2]` 内的弧度；`|x| > 1.0` 返回 `NaN`。

### `asinh_f32`

```ae
@public
func asinh_f32(x: f32): f32
```

计算反双曲正弦 `asinh(x)`。

### `asinh_f64`

```ae
@public
func asinh_f64(x: f64): f64
```

计算反双曲正弦 `asinh(x) = ln(x + √(x² + 1))`（保留 `±0.0` 符号，大值无平方上溢）。

### `atan2_f32`

```ae
@public
func atan2_f32(y: f32, x: f32): f32
```

计算四象限反正切 `atan2(y, x)`，返回 `[-π, π]` 内的弧度。

### `atan2_f64`

```ae
@public
func atan2_f64(y: f64, x: f64): f64
```

计算四象限反正切 `atan2(y, x)`，返回 `[-π, π]` 内的弧度，完整遵循 IEEE 754 边界规则。

### `atan_f32`

```ae
@public
func atan_f32(x: f32): f32
```

计算反正切 `atan(x)`，返回 `[-π/2, π/2]` 内的弧度。

### `atan_f64`

```ae
@public
func atan_f64(x: f64): f64
```

计算反正切 `atan(x)`，返回 `[-π/2, π/2]` 内的弧度（保留 `±0.0` 符号）。

### `atanh_f32`

```ae
@public
func atanh_f32(x: f32): f32
```

计算反双曲正切 `atanh(x)`（`|x| > 1.0` 返回 `NaN`，`x == ±1.0` 返回 `±Inf`）。

### `atanh_f64`

```ae
@public
func atanh_f64(x: f64): f64
```

计算反双曲正切 `atanh(x)`（`|x| > 1.0` 返回 `NaN`，`x == ±1.0` 返回 `±Inf`，保留 `±0.0` 符号）。

### `cbrt_f32`

```ae
@public
func cbrt_f32(x: f32): f32
```

计算 `x` 的立方根 `x^(1/3)`（保留 `±0.0` 与负号）。

### `cbrt_f64`

```ae
@public
func cbrt_f64(x: f64): f64
```

计算 `x` 的立方根 `x^(1/3)`（保留 `±0.0` 与负号，目标精度 ≤ 1 ULP）。

### `ceil_f32`

```ae
@public
func ceil_f32(x: f32): f32
```

向上取整，返回不小于 `x` 的最小整数（保留 `±0.0` 符号）。

### `ceil_f64`

```ae
@public
func ceil_f64(x: f64): f64
```

向上取整，返回不小于 `x` 的最小整数（保留 `±0.0` 符号）。

### `checked_pow_i32`

```ae
@public
func checked_pow_i32(base: i32, exp: u32): Result$[i32, Error]
```

计算 `base` 的 `exp` 次整数幂（`0^0 == Ok{ 1 }`）；溢出或下溢时返回 `ErrorKind::Overflow` / `Underflow`。

### `checked_pow_i64`

```ae
@public
func checked_pow_i64(base: i64, exp: u32): Result$[i64, Error]
```

计算 `base` 的 `exp` 次整数幂（`0^0 == Ok{ 1 }`）；溢出或下溢时返回 `ErrorKind::Overflow` / `Underflow`。

### `checked_pow_isize`

```ae
@public
func checked_pow_isize(base: isize, exp: u32): Result$[isize, Error]
```

计算 `base` 的 `exp` 次整数幂（`0^0 == Ok{ 1 }`）；溢出或下溢时返回 `ErrorKind::Overflow` / `Underflow`。

### `checked_pow_u32`

```ae
@public
func checked_pow_u32(base: u32, exp: u32): Result$[u32, Error]
```

计算 `base` 的 `exp` 次整数幂（`0^0 == Ok{ 1 }`）；溢出时返回 `ErrorKind::Overflow`。

### `checked_pow_u64`

```ae
@public
func checked_pow_u64(base: u64, exp: u32): Result$[u64, Error]
```

计算 `base` 的 `exp` 次整数幂（`0^0 == Ok{ 1 }`）；溢出时返回 `ErrorKind::Overflow`。

### `checked_pow_usize`

```ae
@public
func checked_pow_usize(base: usize, exp: u32): Result$[usize, Error]
```

计算 `base` 的 `exp` 次整数幂（`0^0 == Ok{ 1 }`）；溢出时返回 `ErrorKind::Overflow`。

### `cos_f32`

```ae
@public
func cos_f32(x: f32): f32
```

计算余弦 `cos(x)`（`x` 为弧度）。

### `cos_f64`

```ae
@public
func cos_f64(x: f64): f64
```

计算余弦 `cos(x)`（`x` 为弧度，任意有限大值均经 Payne-Hanek 精确归约）。

### `cosh_f32`

```ae
@public
func cosh_f32(x: f32): f32
```

计算双曲余弦 `cosh(x)`。

### `cosh_f64`

```ae
@public
func cosh_f64(x: f64): f64
```

计算双曲余弦 `cosh(x) = (e^x + e^-x) / 2`（临界区无中间上溢）。

### `cospi_f32`

```ae
@public
func cospi_f32(x: f32): f32
```

计算精确半周期余弦 `cos(π * x)`（对任意半整数严格返回 `+0.0`）。

### `cospi_f64`

```ae
@public
func cospi_f64(x: f64): f64
```

计算精确半周期余弦 `cos(π * x)`（对任意半整数 `n + 0.5` 严格返回 `+0.0`，无 π 截断误差）。

### `div_ceil_u32`

```ae
@public
func div_ceil_u32(lhs: u32, rhs: u32): u32
```

计算 `⌈lhs / rhs⌉`（全值域无加法溢出）。

#### Traps
当 `rhs == 0` 时触发整数除零 trap。

### `div_ceil_u64`

```ae
@public
func div_ceil_u64(lhs: u64, rhs: u64): u64
```

计算 `⌈lhs / rhs⌉`（全值域无加法溢出）。

#### Traps
当 `rhs == 0` 时触发整数除零 trap。

### `div_ceil_usize`

```ae
@public
func div_ceil_usize(lhs: usize, rhs: usize): usize
```

计算 `⌈lhs / rhs⌉`（全值域无加法溢出）。

#### Traps
当 `rhs == 0` 时触发整数除零 trap。

### `div_euclid_i32`

```ae
@public
func div_euclid_i32(lhs: i32, rhs: i32): i32
```

计算有符号整数的欧几里得商 `q`，满足 `lhs == q * rhs + r` 且 `0 <= r < |rhs|`。

#### Traps
当 `rhs == 0` 或 `lhs == i32::MIN && rhs == -1` 时触发 trap。

### `div_euclid_i64`

```ae
@public
func div_euclid_i64(lhs: i64, rhs: i64): i64
```

计算有符号整数的欧几里得商 `q`，满足 `lhs == q * rhs + r` 且 `0 <= r < |rhs|`。

#### Traps
当 `rhs == 0` 或 `lhs == i64::MIN && rhs == -1` 时触发 trap。

### `div_euclid_isize`

```ae
@public
func div_euclid_isize(lhs: isize, rhs: isize): isize
```

计算有符号整数的欧几里得商 `q`，满足 `lhs == q * rhs + r` 且 `0 <= r < |rhs|`。

#### Traps
当 `rhs == 0` 或 `lhs == isize::MIN && rhs == -1` 时触发 trap。

### `div_floor_i32`

```ae
@public
func div_floor_i32(lhs: i32, rhs: i32): i32
```

计算有符号整数的向下取整除法 `⌊lhs / rhs⌋`（向负无穷取整）。

#### Traps
当 `rhs == 0` 或 `lhs == i32::MIN && rhs == -1` 时触发 trap。

### `div_floor_i64`

```ae
@public
func div_floor_i64(lhs: i64, rhs: i64): i64
```

计算有符号整数的向下取整除法 `⌊lhs / rhs⌋`（向负无穷取整）。

#### Traps
当 `rhs == 0` 或 `lhs == i64::MIN && rhs == -1` 时触发 trap。

### `div_floor_isize`

```ae
@public
func div_floor_isize(lhs: isize, rhs: isize): isize
```

计算有符号整数的向下取整除法 `⌊lhs / rhs⌋`（向负无穷取整）。

#### Traps
当 `rhs == 0` 或 `lhs == isize::MIN && rhs == -1` 时触发 trap。

### `erf_f32`

```ae
@public
func erf_f32(x: f32): f32
```

计算高斯误差函数 `erf(x)`。

### `erf_f64`

```ae
@public
func erf_f64(x: f64): f64
```

计算高斯误差函数 `erf(x) = (2/√π) ∫₀ˣ e^(-t²) dt`（保留 `±0.0` 符号）。

### `erfc_f32`

```ae
@public
func erfc_f32(x: f32): f32
```

计算互补误差函数 `erfc(x) = 1 - erf(x)`。

### `erfc_f64`

```ae
@public
func erfc_f64(x: f64): f64
```

计算互补误差函数 `erfc(x) = 1 - erf(x)`，在正大值区域避免相消并精确覆盖次正规区间。

### `exp10_f32`

```ae
@public
func exp10_f32(x: f32): f32
```

计算以 10 为底的指数 `10^x`。

### `exp10_f64`

```ae
@public
func exp10_f64(x: f64): f64
```

计算以 10 为底的指数 `10^x`（对 `0..=22` 整数幂为 0 ULP 精确值）。

### `exp2_f32`

```ae
@public
func exp2_f32(x: f32): f32
```

计算以 2 为底的指数 `2^x`（对整数幂为 0 ULP 精确值）。

### `exp2_f64`

```ae
@public
func exp2_f64(x: f64): f64
```

计算以 2 为底的指数 `2^x`（对整数幂为 0 ULP 精确值）。

### `exp_f32`

```ae
@public
func exp_f32(x: f32): f32
```

计算自然指数 `e^x`。

### `exp_f64`

```ae
@public
func exp_f64(x: f64): f64
```

计算自然指数 `e^x`。

### `expm1_f32`

```ae
@public
func expm1_f32(x: f32): f32
```

精确计算 `e^x - 1`，在 `x` 接近 0 时避免有效数字相消。

### `expm1_f64`

```ae
@public
func expm1_f64(x: f64): f64
```

精确计算 `e^x - 1`，在 `x` 接近 0 时避免有效数字相消。

### `floor_f32`

```ae
@public
func floor_f32(x: f32): f32
```

向下取整，返回不大于 `x` 的最大整数（保留 `±0.0` 符号）。

### `floor_f64`

```ae
@public
func floor_f64(x: f64): f64
```

向下取整，返回不大于 `x` 的最大整数（保留 `±0.0` 符号）。

### `fma_f32`

```ae
@public
func fma_f32(a: f32, b: f32, c: f32): f32
```

精确计算融合乘加 `a * b + c`（单次 IEEE 754 舍入，0 ULP 误差）。

### `fma_f64`

```ae
@public
func fma_f64(a: f64, b: f64, c: f64): f64
```

精确计算融合乘加 `a * b + c`（单次 IEEE 754 舍入，0 ULP 误差）。

### `fmod_f32`

```ae
@public
func fmod_f32(x: f32, y: f32): f32
```

精确计算浮点截断余数 `x - trunc(x / y) * y`（0 ULP，结果与 `x` 同号）。
当 `x` 为 `±Inf`、`y` 为 `±0.0` 或任一参数为 `NaN` 时返回 `NaN`。

### `fmod_f64`

```ae
@public
func fmod_f64(x: f64, y: f64): f64
```

精确计算浮点截断余数 `x - trunc(x / y) * y`（0 ULP，结果与 `x` 同号）。
当 `x` 为 `±Inf`、`y` 为 `±0.0` 或任一参数为 `NaN` 时返回 `NaN`。

### `fract_f32`

```ae
@public
func fract_f32(x: f32): f32
```

返回 `x` 的小数部分 `x - trunc_f32(x)`（与 `x` 同号；`±Inf` 与 `NaN` 返回 `NaN`）。

### `fract_f64`

```ae
@public
func fract_f64(x: f64): f64
```

返回 `x` 的小数部分 `x - trunc_f64(x)`（与 `x` 同号；`±Inf` 与 `NaN` 返回 `NaN`）。

### `frexp_f32`

```ae
@public
func frexp_f32(x: f32): FrexpF32
```

将 `x` 分解为规格化尾数 `m`（`0.5 <= |m| < 1.0`）与 2 的整数指数 `e`，满足 `x == m * 2^e`。
对 `±0.0`、`±Inf`、`NaN` 返回 `{ mantissa = x, exponent = 0 }`。

### `frexp_f64`

```ae
@public
func frexp_f64(x: f64): FrexpF64
```

将 `x` 分解为规格化尾数 `m`（`0.5 <= |m| < 1.0`）与 2 的整数指数 `e`，满足 `x == m * 2^e`。
对 `±0.0`、`±Inf`、`NaN` 返回 `{ mantissa = x, exponent = 0 }`。

### `gcd_u32`

```ae
@public
func gcd_u32(a: u32, b: u32): u32
```

计算 `a` 与 `b` 的最大公约数（`gcd(0, n) == n`，`gcd(0, 0) == 0`）。

### `gcd_u64`

```ae
@public
func gcd_u64(a: u64, b: u64): u64
```

计算 `a` 与 `b` 的最大公约数（`gcd(0, n) == n`，`gcd(0, 0) == 0`）。

### `gcd_usize`

```ae
@public
func gcd_usize(a: usize, b: usize): usize
```

计算 `a` 与 `b` 的最大公约数（`gcd(0, n) == n`，`gcd(0, 0) == 0`）。

### `hypot3_f32`

```ae
@public
func hypot3_f32(x: f32, y: f32, z: f32): f32
```

计算三维欧几里得范数 `√(x² + y² + z²)`，避免中间平方上溢与下溢。
任一参数为 `±Inf` 时返回 `+Inf`（即使其余参数为 `NaN`）。

### `hypot3_f64`

```ae
@public
func hypot3_f64(x: f64, y: f64, z: f64): f64
```

计算三维欧几里得范数 `√(x² + y² + z²)`，避免中间平方上溢与下溢。
任一参数为 `±Inf` 时返回 `+Inf`（即使其余参数为 `NaN`）。

### `hypot_f32`

```ae
@public
func hypot_f32(x: f32, y: f32): f32
```

计算欧几里得斜边长 `√(x² + y²)`，避免中间平方上溢与下溢。
遵循 IEEE 754 约定：任一参数为 `±Inf` 时返回 `+Inf`（即使另一参数为 `NaN`）。

### `hypot_f64`

```ae
@public
func hypot_f64(x: f64, y: f64): f64
```

计算欧几里得斜边长 `√(x² + y²)`，避免中间平方上溢与下溢。
遵循 IEEE 754 约定：任一参数为 `±Inf` 时返回 `+Inf`（即使另一参数为 `NaN`）。

### `ilog10_u32`

```ae
@public
func ilog10_u32(n: u32): Result$[u32, Error]
```

返回 `⌊log₁₀(n)⌋`；当 `n == 0` 时返回 `ErrorKind::InvalidArgument`。

### `ilog10_u64`

```ae
@public
func ilog10_u64(n: u64): Result$[u32, Error]
```

返回 `⌊log₁₀(n)⌋`；当 `n == 0` 时返回 `ErrorKind::InvalidArgument`。

### `ilog10_usize`

```ae
@public
func ilog10_usize(n: usize): Result$[u32, Error]
```

返回 `⌊log₁₀(n)⌋`；当 `n == 0` 时返回 `ErrorKind::InvalidArgument`。

### `ilog2_u32`

```ae
@public
func ilog2_u32(n: u32): Result$[u32, Error]
```

返回 `⌊log₂(n)⌋`；当 `n == 0` 时返回 `ErrorKind::InvalidArgument`。

### `ilog2_u64`

```ae
@public
func ilog2_u64(n: u64): Result$[u32, Error]
```

返回 `⌊log₂(n)⌋`；当 `n == 0` 时返回 `ErrorKind::InvalidArgument`。

### `ilog2_usize`

```ae
@public
func ilog2_usize(n: usize): Result$[u32, Error]
```

返回 `⌊log₂(n)⌋`；当 `n == 0` 时返回 `ErrorKind::InvalidArgument`。

### `ilog_u32`

```ae
@public
func ilog_u32(n: u32, base: u32): Result$[u32, Error]
```

返回 `⌊log_base(n)⌋`；当 `n == 0` 或 `base < 2` 时返回 `ErrorKind::InvalidArgument`。

### `ilog_u64`

```ae
@public
func ilog_u64(n: u64, base: u64): Result$[u32, Error]
```

返回 `⌊log_base(n)⌋`；当 `n == 0` 或 `base < 2` 时返回 `ErrorKind::InvalidArgument`。

### `ilog_usize`

```ae
@public
func ilog_usize(n: usize, base: usize): Result$[u32, Error]
```

返回 `⌊log_base(n)⌋`；当 `n == 0` 或 `base < 2` 时返回 `ErrorKind::InvalidArgument`。

### `ilogb_f32`

```ae
@public
func ilogb_f32(x: f32): Result$[i32, Error]
```

返回有限非零 `x` 的无偏二进制指数 `⌊log₂(|x|)⌋`（含次正规数）；
当 `x` 为 `±0.0`、`±Inf` 或 `NaN` 时返回 `ErrorKind::InvalidArgument`。

### `ilogb_f64`

```ae
@public
func ilogb_f64(x: f64): Result$[i32, Error]
```

返回有限非零 `x` 的无偏二进制指数 `⌊log₂(|x|)⌋`（含次正规数）；
当 `x` 为 `±0.0`、`±Inf` 或 `NaN` 时返回 `ErrorKind::InvalidArgument`。

### `isqrt_u32`

```ae
@public
func isqrt_u32(n: u32): u32
```

返回不大于 √`n` 的最大整数（精确整数平方根，全值域无溢出）。

### `isqrt_u64`

```ae
@public
func isqrt_u64(n: u64): u64
```

返回不大于 √`n` 的最大整数（精确整数平方根，全值域无溢出）。

### `isqrt_usize`

```ae
@public
func isqrt_usize(n: usize): usize
```

返回不大于 √`n` 的最大整数（精确整数平方根，全值域无溢出）。

### `lcm_u32`

```ae
@public
func lcm_u32(a: u32, b: u32): Result$[u32, Error]
```

计算 `a` 与 `b` 的最小公倍数；任一参数为 `0` 时返回 `Ok{ 0 }`，结果溢出时返回 `ErrorKind::Overflow`。

### `lcm_u64`

```ae
@public
func lcm_u64(a: u64, b: u64): Result$[u64, Error]
```

计算 `a` 与 `b` 的最小公倍数；任一参数为 `0` 时返回 `Ok{ 0 }`，结果溢出时返回 `ErrorKind::Overflow`。

### `lcm_usize`

```ae
@public
func lcm_usize(a: usize, b: usize): Result$[usize, Error]
```

计算 `a` 与 `b` 的最小公倍数；任一参数为 `0` 时返回 `Ok{ 0 }`，结果溢出时返回 `ErrorKind::Overflow`。

### `ldexp_f32`

```ae
@public
func ldexp_f32(x: f32, exp: i32): f32
```

精确计算 `x * 2^exp`（等价于 IEEE 754 `scalbnf`，无中间次正规双重舍入）。

### `ldexp_f64`

```ae
@public
func ldexp_f64(x: f64, exp: i32): f64
```

精确计算 `x * 2^exp`（等价于 IEEE 754 `scalbn`，无中间次正规双重舍入）。

### `lerp_f32`

```ae
@public
func lerp_f32(a: f32, b: f32, t: f32): f32
```

线性插值 `a + t * (b - a)`，保证端点精确（`t == 0` 返回 `a`，`t == 1` 返回 `b`）与单调性。

### `lerp_f64`

```ae
@public
func lerp_f64(a: f64, b: f64, t: f64): f64
```

线性插值 `a + t * (b - a)`，保证端点精确（`t == 0` 返回 `a`，`t == 1` 返回 `b`）与单调性。

### `lgamma_f32`

```ae
@public
func lgamma_f32(x: f32): LgammaF32
```

计算对数伽马函数 `ln(|Γ(x)|)` 及 `Γ(x)` 的符号。

### `lgamma_f64`

```ae
@public
func lgamma_f64(x: f64): LgammaF64
```

计算对数伽马函数 `ln(|Γ(x)|)` 及 `Γ(x)` 的符号（`±0.0` 与负整数处返回 `+Inf`）。

### `ln_f32`

```ae
@public
func ln_f32(x: f32): f32
```

计算自然对数 `ln(x)`（`x == 0` 返回 `-Inf`，`x < 0` 返回 `NaN`）。

### `ln_f64`

```ae
@public
func ln_f64(x: f64): f64
```

计算自然对数 `ln(x)`（`x == 0` 返回 `-Inf`，`x < 0` 返回 `NaN`）。

### `log10_f32`

```ae
@public
func log10_f32(x: f32): f32
```

计算以 10 为底的对数 `log₁₀(x)`。

### `log10_f64`

```ae
@public
func log10_f64(x: f64): f64
```

计算以 10 为底的对数 `log₁₀(x)`。

### `log1p_f32`

```ae
@public
func log1p_f32(x: f32): f32
```

精确计算 `ln(1 + x)`，在 `x` 接近 0 时避免有效数字相消。

### `log1p_f64`

```ae
@public
func log1p_f64(x: f64): f64
```

精确计算 `ln(1 + x)`，在 `x` 接近 0 时避免有效数字相消。

### `log2_f32`

```ae
@public
func log2_f32(x: f32): f32
```

计算以 2 为底的对数 `log₂(x)`（对 2 的精确整数次幂为 0 ULP）。

### `log2_f64`

```ae
@public
func log2_f64(x: f64): f64
```

计算以 2 为底的对数 `log₂(x)`（对 2 的精确整数次幂为 0 ULP）。

### `log_f32`

```ae
@public
func log_f32(x: f32, base: f32): f32
```

计算以 `base` 为底的对数 `log_base(x)`；当 `base <= 0` 或 `base == 1` 时返回 `NaN`。

### `log_f64`

```ae
@public
func log_f64(x: f64, base: f64): f64
```

计算以 `base` 为底的对数 `log_base(x)`；当 `base <= 0` 或 `base == 1` 时返回 `NaN`。

### `midpoint_f32`

```ae
@public
func midpoint_f32(a: f32, b: f32): f32
```

无溢出、无次正规下溢地计算 `a` 与 `b` 的浮点中点 `(a + b) / 2`。

### `midpoint_f64`

```ae
@public
func midpoint_f64(a: f64, b: f64): f64
```

无溢出、无次正规下溢地计算 `a` 与 `b` 的浮点中点 `(a + b) / 2`。

### `midpoint_i32`

```ae
@public
func midpoint_i32(a: i32, b: i32): i32
```

无溢出计算有符号整数 `a` 与 `b` 的中点（当 `a + b` 为奇数时向 `a` 方向取整）。

### `midpoint_i64`

```ae
@public
func midpoint_i64(a: i64, b: i64): i64
```

无溢出计算有符号整数 `a` 与 `b` 的中点（当 `a + b` 为奇数时向 `a` 方向取整）。

### `midpoint_isize`

```ae
@public
func midpoint_isize(a: isize, b: isize): isize
```

无溢出计算有符号整数 `a` 与 `b` 的中点（当 `a + b` 为奇数时向 `a` 方向取整）。

### `midpoint_u32`

```ae
@public
func midpoint_u32(a: u32, b: u32): u32
```

无溢出计算 `a` 与 `b` 的中点（当 `a + b` 为奇数时向 `a` 方向取整）。

### `midpoint_u64`

```ae
@public
func midpoint_u64(a: u64, b: u64): u64
```

无溢出计算 `a` 与 `b` 的中点（当 `a + b` 为奇数时向 `a` 方向取整）。

### `midpoint_usize`

```ae
@public
func midpoint_usize(a: usize, b: usize): usize
```

无溢出计算 `a` 与 `b` 的中点（当 `a + b` 为奇数时向 `a` 方向取整）。

### `modf_f32`

```ae
@public
func modf_f32(x: f32): ModfF32
```

将 `x` 拆分为整数部分与小数部分，两者均保留 `x` 的符号。
对 `±Inf` 返回 `{ integral = x, fractional = ±0.0 }`；对 `NaN` 返回 `{ NaN, NaN }`。

### `modf_f64`

```ae
@public
func modf_f64(x: f64): ModfF64
```

将 `x` 拆分为整数部分与小数部分，两者均保留 `x` 的符号。
对 `±Inf` 返回 `{ integral = x, fractional = ±0.0 }`；对 `NaN` 返回 `{ NaN, NaN }`。

### `mul_add_f32`

```ae
@public
func mul_add_f32(a: f32, b: f32, c: f32): f32
```

宽松乘加 `a * b + c`：目标支持硬件 FMA 时发射融合乘加，否则退化为 `a * b + c`（零 `libm`）。

### `mul_add_f64`

```ae
@public
func mul_add_f64(a: f64, b: f64, c: f64): f64
```

宽松乘加 `a * b + c`：目标支持硬件 FMA 时发射融合乘加，否则退化为 `a * b + c`（零 `libm`）。

### `next_after_f32`

```ae
@public
func next_after_f32(from: f32, to: f32): f32
```

返回从 `from` 朝 `to` 方向的下一个可表示 `f32` 浮点数（0 ULP）。

### `next_after_f64`

```ae
@public
func next_after_f64(from: f64, to: f64): f64
```

返回从 `from` 朝 `to` 方向的下一个可表示 `f64` 浮点数（0 ULP）。

### `next_down_f32`

```ae
@public
func next_down_f32(x: f32): f32
```

返回严格小于 `x` 的最大可表示 `f32` 浮点数（IEEE 754 `nextDown`；`-Inf` 返回 `-Inf`，`NaN` 返回 `NaN`）。

### `next_down_f64`

```ae
@public
func next_down_f64(x: f64): f64
```

返回严格小于 `x` 的最大可表示 `f64` 浮点数（IEEE 754 `nextDown`；`-Inf` 返回 `-Inf`，`NaN` 返回 `NaN`）。

### `next_up_f32`

```ae
@public
func next_up_f32(x: f32): f32
```

返回严格大于 `x` 的最小可表示 `f32` 浮点数（IEEE 754 `nextUp`；`+Inf` 返回 `+Inf`，`NaN` 返回 `NaN`）。

### `next_up_f64`

```ae
@public
func next_up_f64(x: f64): f64
```

返回严格大于 `x` 的最小可表示 `f64` 浮点数（IEEE 754 `nextUp`；`+Inf` 返回 `+Inf`，`NaN` 返回 `NaN`）。

### `pow_f32`

```ae
@public
func pow_f32(x: f32, y: f32): f32
```

计算一般实数幂 `x^y`，完整遵循 IEEE 754 边界规则。

### `pow_f64`

```ae
@public
func pow_f64(x: f64, y: f64): f64
```

计算一般实数幂 `x^y`，完整遵循 IEEE 754 边界规则，目标精度 ≤ 1 ULP。

### `powi_f32`

```ae
@public
func powi_f32(base: f32, exp: i32): f32
```

计算浮点数的整数次幂 `base^exp`（`base^0 == 1.0`，支持负指数与 `i32::MIN`）。

### `powi_f64`

```ae
@public
func powi_f64(base: f64, exp: i32): f64
```

计算浮点数的整数次幂 `base^exp`（`base^0 == 1.0`，支持负指数与 `i32::MIN`）。

### `rem_euclid_f32`

```ae
@public
func rem_euclid_f32(x: f32, y: f32): f32
```

计算浮点欧几里得非负余数，对有限非零 `y` 保证结果非负（`0.0 <= r <= |y|`）。

### `rem_euclid_f64`

```ae
@public
func rem_euclid_f64(x: f64, y: f64): f64
```

计算浮点欧几里得非负余数，对有限非零 `y` 保证结果非负（`0.0 <= r <= |y|`）。

### `rem_euclid_i32`

```ae
@public
func rem_euclid_i32(lhs: i32, rhs: i32): i32
```

计算有符号整数的欧几里得非负余数 `r`，满足 `0 <= r < |rhs|`（`rhs == i32::MIN` 亦无溢出）。

#### Traps
当 `rhs == 0` 或 `lhs == i32::MIN && rhs == -1` 时触发 trap。

### `rem_euclid_i64`

```ae
@public
func rem_euclid_i64(lhs: i64, rhs: i64): i64
```

计算有符号整数的欧几里得非负余数 `r`，满足 `0 <= r < |rhs|`（`rhs == i64::MIN` 亦无溢出）。

#### Traps
当 `rhs == 0` 或 `lhs == i64::MIN && rhs == -1` 时触发 trap。

### `rem_euclid_isize`

```ae
@public
func rem_euclid_isize(lhs: isize, rhs: isize): isize
```

计算有符号整数的欧几里得非负余数 `r`，满足 `0 <= r < |rhs|`（`rhs == isize::MIN` 亦无溢出）。

#### Traps
当 `rhs == 0` 或 `lhs == isize::MIN && rhs == -1` 时触发 trap。

### `remainder_f32`

```ae
@public
func remainder_f32(x: f32, y: f32): f32
```

精确计算 IEEE 754 余数 `x - n * y`，其中 `n` 为最接近 `x / y` 的整数（中点取偶数，0 ULP）。

### `remainder_f64`

```ae
@public
func remainder_f64(x: f64, y: f64): f64
```

精确计算 IEEE 754 余数 `x - n * y`，其中 `n` 为最接近 `x / y` 的整数（中点取偶数，0 ULP）。

### `round_even_f32`

```ae
@public
func round_even_f32(x: f32): f32
```

舍入到最近整数，中点值（`.5`）向最近偶数舍入（IEEE 754 银行家舍入）。

### `round_even_f64`

```ae
@public
func round_even_f64(x: f64): f64
```

舍入到最近整数，中点值（`.5`）向最近偶数舍入（IEEE 754 银行家舍入）。

### `round_f32`

```ae
@public
func round_f32(x: f32): f32
```

四舍五入到最近整数，中点值（`.5`）远离零方向舍入（保留 `±0.0` 符号）。

### `round_f64`

```ae
@public
func round_f64(x: f64): f64
```

四舍五入到最近整数，中点值（`.5`）远离零方向舍入（保留 `±0.0` 符号）。

### `signum_f32`

```ae
@public
func signum_f32(x: f32): f32
```

返回 `x` 的符号值：非负（含 `+0.0`）返回 `+1.0`，负（含 `-0.0`）返回 `-1.0`，`NaN` 返回 `NaN`。

### `signum_f64`

```ae
@public
func signum_f64(x: f64): f64
```

返回 `x` 的符号值：非负（含 `+0.0`）返回 `+1.0`，负（含 `-0.0`）返回 `-1.0`，`NaN` 返回 `NaN`。

### `signum_i32`

```ae
@public
func signum_i32(x: i32): i32
```

返回有符号整数 `x` 的符号值（负返回 `-1`，零返回 `0`，正返回 `1`）。

### `signum_i64`

```ae
@public
func signum_i64(x: i64): i64
```

返回有符号整数 `x` 的符号值（负返回 `-1`，零返回 `0`，正返回 `1`）。

### `signum_isize`

```ae
@public
func signum_isize(x: isize): isize
```

返回有符号整数 `x` 的符号值（负返回 `-1`，零返回 `0`，正返回 `1`）。

### `sin_f32`

```ae
@public
func sin_f32(x: f32): f32
```

计算正弦 `sin(x)`（`x` 为弧度）。

### `sin_f64`

```ae
@public
func sin_f64(x: f64): f64
```

计算正弦 `sin(x)`（`x` 为弧度，任意有限大值均经 Payne-Hanek 精确归约）。

### `sincos_f32`

```ae
@public
func sincos_f32(x: f32): SincosF32
```

一次归约同时计算 `sin(x)` 与 `cos(x)`（`x` 为弧度）。

### `sincos_f64`

```ae
@public
func sincos_f64(x: f64): SincosF64
```

一次归约同时计算 `sin(x)` 与 `cos(x)`（`x` 为弧度）。

### `sinh_f32`

```ae
@public
func sinh_f32(x: f32): f32
```

计算双曲正弦 `sinh(x)`。

### `sinh_f64`

```ae
@public
func sinh_f64(x: f64): f64
```

计算双曲正弦 `sinh(x) = (e^x - e^-x) / 2`（保留 `±0.0` 符号，临界区无中间上溢）。

### `sinpi_f32`

```ae
@public
func sinpi_f32(x: f32): f32
```

计算精确半周期正弦 `sin(π * x)`（对任意整数严格返回 `±0.0`）。

### `sinpi_f64`

```ae
@public
func sinpi_f64(x: f64): f64
```

计算精确半周期正弦 `sin(π * x)`（对任意整数 `n` 严格返回与 `n` 同号的 `±0.0`，无 π 截断误差）。

### `sqrt_f32`

```ae
@public
func sqrt_f32(x: f32): f32
```

计算 `x` 的平方根（转发至 `Intrinsics::sqrt_f32`，遵循 IEEE 754 0.5 ULP 精确舍入）。

### `sqrt_f64`

```ae
@public
func sqrt_f64(x: f64): f64
```

计算 `x` 的平方根（转发至 `Intrinsics::sqrt_f64`，遵循 IEEE 754 0.5 ULP 精确舍入）。

### `tan_f32`

```ae
@public
func tan_f32(x: f32): f32
```

计算正切 `tan(x)`（`x` 为弧度）。

### `tan_f64`

```ae
@public
func tan_f64(x: f64): f64
```

计算正切 `tan(x)`（`x` 为弧度）。

### `tanh_f32`

```ae
@public
func tanh_f32(x: f32): f32
```

计算双曲正切 `tanh(x)`。

### `tanh_f64`

```ae
@public
func tanh_f64(x: f64): f64
```

计算双曲正切 `tanh(x) = sinh(x) / cosh(x)`（保留 `±0.0` 符号）。

### `tgamma_f32`

```ae
@public
func tgamma_f32(x: f32): f32
```

计算伽马函数 `Γ(x)`。

### `tgamma_f64`

```ae
@public
func tgamma_f64(x: f64): f64
```

计算伽马函数 `Γ(x)`（正整数 `1..=23` 给出精确阶乘 `(n-1)!`，负整数与 `-Inf` 返回 `NaN`）。

### `to_degrees_f32`

```ae
@public
func to_degrees_f32(rad: f32): f32
```

将弧度 `rad` 转换为角度（`rad * 180 / π`）。

### `to_degrees_f64`

```ae
@public
func to_degrees_f64(rad: f64): f64
```

将弧度 `rad` 转换为角度（`rad * 180 / π`）。

### `to_radians_f32`

```ae
@public
func to_radians_f32(deg: f32): f32
```

将角度 `deg` 转换为弧度（`deg * π / 180`）。

### `to_radians_f64`

```ae
@public
func to_radians_f64(deg: f64): f64
```

将角度 `deg` 转换为弧度（`deg * π / 180`）。

### `trunc_f32`

```ae
@public
func trunc_f32(x: f32): f32
```

向零截断 `x` 的小数部分，返回整数部分（保留 `±0.0` 符号）。

### `trunc_f64`

```ae
@public
func trunc_f64(x: f64): f64
```

向零截断 `x` 的小数部分，返回整数部分（保留 `±0.0` 符号）。
