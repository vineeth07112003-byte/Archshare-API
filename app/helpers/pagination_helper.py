from __future__ import annotations


def to_offset(page: int, limit: int) -> int:
    return (max(page, 1) - 1) * max(limit, 1)

