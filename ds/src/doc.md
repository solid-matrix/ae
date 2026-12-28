`ae/ds` 是 aelang 官方纯算法通用数据结构与集合库，零操作系统依赖、零外部库依赖，所有公开类型与函数扁平导出在根命名空间下。

- **显式分配器与零分配空构造**：动态容器内嵌 `core::Allocator`（对齐 `core::Buffer`），`new(alloc)` 零堆分配，`destroy` 幂等释放底层内存，失败路径提供强 OOM 异常安全保证。
- **浅层值语义**：aelang 无隐式析构，容器 `destroy` 仅释放自身缓冲；嵌套拥有型元素可通过 `destroy_with` / `clear_with` / `truncate_with` 传入 `T::destroy` 回调显式清理。
- **与 `core` 无缝衔接**：通过 `as_view()` / `as_slice()` 零拷贝投影为 `View$[T]` / `Slice$[T]`，复用 `core` 标准泛型契约（`equal`、`compare`、`hash`、`format`）。

## 模块总览

| 分类 | 公开类型与函数 |
| --- | --- |
| 线性容器 | `List$[T]` |
