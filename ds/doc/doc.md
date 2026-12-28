# ae_ds

> Target: `windows-x86_64-gnu`

`ae/ds` 是 aelang 官方纯算法通用数据结构与集合库，零操作系统依赖、零外部库依赖，所有公开类型与函数扁平导出在根命名空间下。

- **显式分配器与零分配空构造**：动态容器内嵌 `core::Allocator`（对齐 `core::Buffer`），`new(alloc)` 零堆分配，`destroy` 幂等释放底层内存，失败路径提供强 OOM 异常安全保证。
- **浅层值语义**：aelang 无隐式析构，容器 `destroy` 仅释放自身缓冲；嵌套拥有型元素可通过 `destroy_with` / `clear_with` / `truncate_with` 传入 `T::destroy` 回调显式清理。
- **与 `core` 无缝衔接**：通过 `as_view()` / `as_slice()` 零拷贝投影为 `View$[T]` / `Slice$[T]`，复用 `core` 标准泛型契约（`equal`、`compare`、`hash`、`format`）。

## 模块总览

| 分类 | 公开类型与函数 |
| --- | --- |
| 线性容器 | `List$[T]` |

## Index

### Types

| Name | Kind | Summary |
| --- | --- | --- |
| [`List`](#struct-list) | `struct` | 显式分配器管理的连续动态数组（兼作栈使用）。 |

## Types

### `struct List`

```ae
@public
struct List$[T] {
    // private fields
}
```

显式分配器管理的连续动态数组（兼作栈使用）。

#### Ownership
由 `List$[T]::new` / `new_with_cap` / `new_from_view` 构造，使用完毕须调用 `List$[T]::destroy`（或嵌套拥有型元素调用 `destroy_with`）归还底层内存；销毁操作幂等。

#### `List::allocator`

```ae
@public
func List$[T]::allocator(l: &readonly List$[T]): Allocator
```

返回列表绑定的分配器副本。

#### `List::as_slice`

```ae
@public
func List$[T]::as_slice(l: &List$[T]): Slice$[T]
```

借出指向所有有效元素的可变切片（零拷贝）。

#### `List::as_view`

```ae
@public
func List$[T]::as_view(l: &readonly List$[T]): View$[T]
```

借出指向所有有效元素的只读视图（零拷贝）。

#### `List::at`

```ae
@public
func List$[T]::at(l: &List$[T], index: usize): &T
```

返回 `index` 处元素的可变引用。

##### Traps
当 `index >= len` 时触发 `trap`。

#### `List::cap`

```ae
@public
func List$[T]::cap(l: &readonly List$[T]): usize
```

返回列表当前已分配的元素容量。

#### `List::clear`

```ae
@public
func List$[T]::clear(l: &List$[T])
```

清空全部元素（`len` 置 0，保留已分配容量）。

#### `List::clear_with`

```ae
@public
func List$[T]::clear_with(l: &List$[T], elem_destroy: &func(&T))
```

逐元素调用 `elem_destroy` 后清空列表（`len` 置 0，保留已分配容量）。

##### Traps
当 `elem_destroy` 为空函数指针时触发 `trap`。

#### `List::contain`

```ae
@public
func List$[T]::contain(l: &readonly List$[T], needle: T): bool
    require T::equal(T, T): bool
```

判断列表中是否包含等于 `needle` 的元素。

#### `List::destroy`

```ae
@public
func List$[T]::destroy(l: &List$[T])
```

销毁列表并归还底层内存（幂等，不隐式析构单个元素）。

#### `List::destroy_with`

```ae
@public
func List$[T]::destroy_with(l: &List$[T], elem_destroy: &func(&T))
```

先逐元素调用 `elem_destroy` 清理有效元素，再释放底层内存（幂等）。

##### Traps
当 `elem_destroy` 为空函数指针时触发 `trap`。

#### `List::find`

```ae
@public
func List$[T]::find(l: &readonly List$[T], needle: T): Option$[usize]
    require T::equal(T, T): bool
```

从左向右查找首个等于 `needle` 的元素下标；未找到时返回 `Option::None`。

#### `List::first`

```ae
@public
func List$[T]::first(l: &readonly List$[T]): Option$[T]
```

按值安全读取首元素；列表为空时返回 `Option::None`。

#### `List::get`

```ae
@public
func List$[T]::get(l: &readonly List$[T], index: usize): Result$[T, Error]
```

按值安全读取 `index` 处元素；越界时返回 `ErrorKind::OutOfRange`。

#### `List::insert`

```ae
@public
func List$[T]::insert(l: &List$[T], index: usize, value: T): Status$[Error]
```

在 `index` 处保序插入元素 `value`（允许 `index == len` 等价于尾部追加）。

##### Traps
当 `index > len` 时触发 `trap`。

#### `List::insert_view`

```ae
@public
func List$[T]::insert_view(l: &List$[T], index: usize, items: View$[T]): Status$[Error]
```

在 `index` 处保序批量插入视图 `items`（安全支持传入列表自身的子视图）。

##### Traps
当 `index > len` 时触发 `trap`。

#### `List::is_empty`

```ae
@public
func List$[T]::is_empty(l: &readonly List$[T]): bool
```

判断列表是否为空。

#### `List::last`

```ae
@public
func List$[T]::last(l: &readonly List$[T]): Option$[T]
```

按值安全读取尾元素（兼作栈顶 peek）；列表为空时返回 `Option::None`。

#### `List::len`

```ae
@public
func List$[T]::len(l: &readonly List$[T]): usize
```

返回列表当前有效元素个数。

#### `List::new`

```ae
@public
func List$[T]::new(alloc: Allocator): List$[T]
```

构造一个绑定 `alloc` 的空列表（零堆分配）。

#### `List::new_from_view`

```ae
@public
func List$[T]::new_from_view(alloc: Allocator, items: View$[T]): Result$[List$[T], Error]
```

使用 `alloc` 从只读视图 `items` 浅拷贝构造新列表。

#### `List::new_with_cap`

```ae
@public
func List$[T]::new_with_cap(alloc: Allocator, cap: usize): Result$[List$[T], Error]
```

构造一个绑定 `alloc` 且预分配至少 `cap` 个元素容量的空列表。

#### `List::pop`

```ae
@public
func List$[T]::pop(l: &List$[T]): Option$[T]
```

弹出并返回尾部元素（`O(1)`）；列表为空时返回 `Option::None`。

#### `List::push`

```ae
@public
func List$[T]::push(l: &List$[T], value: T): Status$[Error]
```

在尾部追加元素 `value`（摊还 `O(1)`）。

#### `List::push_view`

```ae
@public
func List$[T]::push_view(l: &List$[T], items: View$[T]): Status$[Error]
```

在尾部批量追加视图 `items`（安全支持传入列表自身的子视图）。

#### `List::push_zeroed`

```ae
@public
func List$[T]::push_zeroed(l: &List$[T]): Result$[&T, Error]
```

在尾部追加一个按字节清零的新槽位并返回其可变引用（便于大结构体零拷贝原地初始化）。

#### `List::put`

```ae
@public
func List$[T]::put(l: &List$[T], index: usize, value: T): Status$[Error]
```

安全写入 `index` 处元素；越界时返回 `ErrorKind::OutOfRange`。

#### `List::remove`

```ae
@public
func List$[T]::remove(l: &List$[T], index: usize): T
```

保序删除并返回 `index` 处元素（`O(n)`）。

##### Traps
当 `index >= len` 时触发 `trap`。

#### `List::replace`

```ae
@public
func List$[T]::replace(l: &List$[T], index: usize, value: T): Result$[T, Error]
```

将 `index` 处元素替换为 `value` 并返回旧值；越界时返回 `ErrorKind::OutOfRange`。

#### `List::reserve`

```ae
@public
func List$[T]::reserve(l: &List$[T], additional: usize): Status$[Error]
```

预留至少还能追加 `additional` 个元素的容量（采用 2 倍几何扩容以保证摊还 `O(1)`）。

#### `List::reserve_exact`

```ae
@public
func List$[T]::reserve_exact(l: &List$[T], additional: usize): Status$[Error]
```

精确预留至少 `len + additional` 的容量，不执行额外几何倍增。

#### `List::resize`

```ae
@public
func List$[T]::resize(l: &List$[T], new_len: usize, fill: T): Status$[Error]
```

将列表长度调整为 `new_len`：变长时用 `fill` 填充新增槽位，变短时截断。

#### `List::resize_zeroed`

```ae
@public
func List$[T]::resize_zeroed(l: &List$[T], new_len: usize): Status$[Error]
```

将列表长度调整为 `new_len`：变长时将新增槽位按字节清零，变短时截断。

#### `List::reverse`

```ae
@public
func List$[T]::reverse(l: &List$[T])
```

原地反转列表元素顺序。

#### `List::shrink_to_fit`

```ae
@public
func List$[T]::shrink_to_fit(l: &List$[T]): Status$[Error]
```

将多余容量收缩至与当前 `len` 相等（`len == 0` 时归还全部底层内存）。

#### `List::swap`

```ae
@public
func List$[T]::swap(l: &List$[T], i: usize, j: usize)
```

交换下标 `i` 与 `j` 处的元素。

##### Traps
当 `i >= len` 或 `j >= len` 时触发 `trap`。

#### `List::swap_remove`

```ae
@public
func List$[T]::swap_remove(l: &List$[T], index: usize): T
```

用尾元素覆盖 `index` 处后删除并返回原 `index` 元素（`O(1)`，不保留相对顺序）。

##### Traps
当 `index >= len` 时触发 `trap`。

#### `List::truncate`

```ae
@public
func List$[T]::truncate(l: &List$[T], new_len: usize)
```

当 `new_len < len` 时将列表截断至 `new_len`；否则无操作。

#### `List::truncate_with`

```ae
@public
func List$[T]::truncate_with(l: &List$[T], new_len: usize, elem_destroy: &func(&T))
```

当 `new_len < len` 时逐个调用 `elem_destroy` 清理 `[new_len, len)` 区间元素后截断至 `new_len`。

##### Traps
当 `elem_destroy` 为空函数指针时触发 `trap`。
