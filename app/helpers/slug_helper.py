from __future__ import annotations

import re
import uuid


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9\s-]", "", value).strip().lower()
    slug = re.sub(r"[\s-]+", "-", slug)
    return slug or f"post-{uuid.uuid4().hex[:8]}"


def make_unique_slug(base_slug: str, exists: bool) -> str:
    if not exists:
        return base_slug
    return f"{base_slug}-{uuid.uuid4().hex[:6]}"

