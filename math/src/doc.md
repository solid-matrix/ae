`ae/math` 是 aelang 官方纯算法数学库，零操作系统依赖、零外部 `libm` 符号依赖，跨 Windows / Linux / macOS 输出一致的 IEEE 754 数值结果。

- `sqrt`、`fma`、`mul_add`、`floor`、`ceil`、`trunc`、`round_even` 直接转发至 `core` 的 `Intrinsics` 硬件原语（无对应硬件指令时由编译器透明回退至纯 aelang 精确软件实现），其余函数均以纯 aelang 位运算与高精度数值算法实现。
- 命名遵循按类型显式后缀约定（`*_f64`、`*_f32`、`*_u64`、`*_u32`、`*_usize`、`*_i64`、`*_i32`、`*_isize`）。
- 取整、浮点分解/缩放、余数、`fma` 与 `next_after`/`next_up`/`next_down` 为精确 IEEE 754 实现（0 ULP 误差）；超越函数与特殊函数（指对数、三角与半周期 `sinpi`/`cospi`、反三角、双曲、幂、立方根、`erf`/`erfc`、`lgamma`/`tgamma`）均完整处理 `±0.0`、`±Inf`、`NaN` 与次正规数边界。
