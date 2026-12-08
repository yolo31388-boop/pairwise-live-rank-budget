"""榜单刷新与计数流水线。

对外接口：
    prepare(items)          预热 / 建立索引（可选）
    process(batch)          批量转换，返回与输入等长的结果列表
    reset()                 清空全部状态，保证两次运行完全隔离

当前探针口径（bench/probe.py 的 KIND = "accuracy"）：
    输入 {"values": [int, ...]}  ->  输出 {"label": sum(values) % LABELS}

实现要点：
- 单遍就地求和，不做中间列表拷贝，不修改入参。
- 每个结果都是独立 dict，重复调用结果完全一致（可比较、可重放）。
- 不持有跨批次的大对象，峰值内存只与单批结果相关。
"""

LABELS = 10


def prepare(items):
    """预热：这里无需建立索引，直接返回。保持幂等，可被多次调用。"""
    # 不保留 items 的引用，避免跨批内存增长。
    return None


def process(batch, options=None):
    """把一批 values 映射为标签。

    返回全新列表，元素为 {"label": int}，与 batch 一一对应且顺序一致。
    """
    if not batch:
        return []
    labels = LABELS
    # 局部变量绑定，循环内少一次全局查找。
    out = []
    append = out.append
    for item in batch:
        append({"label": sum(item["values"]) % labels})
    return out


def reset():
    """清空状态。当前实现无持久状态，保留接口语义。"""
    return None
