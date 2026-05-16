from __future__ import annotations

import os
from functools import lru_cache
from urllib.parse import unquote, urlparse

import httpx
from supabase import Client, create_client
from storage3.utils import StorageException


@lru_cache
def get_supabase() -> Client:
    client = create_client(os.getenv("SUPABASE_URL", "").rstrip("/"), os.getenv("SUPABASE_KEY", ""))
    _force_http1(client)
    return client


def _force_http1(client: Client) -> None:
    """Replace the postgrest httpx session with an HTTP/1.1-only client.

    httpcore's HTTP/2 connection pool on Windows raises WinError 10035
    (WSAEWOULDBLOCK) when a multiplexed connection goes stale between
    requests. HTTP/1.1 keep-alive handles this gracefully instead.
    """
    old = client.postgrest.session
    client.postgrest.session = httpx.Client(
        base_url=old.base_url,
        headers=dict(old.headers),
        timeout=httpx.Timeout(30.0),
        http2=False,
    )


def storage_bucket():
    return get_supabase().storage.from_(os.getenv("SUPABASE_BUCKET", "archshare-images"))


def storage_public_url(object_path: str) -> str:
    return storage_bucket().get_public_url(object_path)


def storage_upload(object_path: str, data: bytes, content_type: str) -> None:
    bucket = storage_bucket()
    bucket.upload(
        object_path,
        data,
        file_options={"content-type": content_type, "upsert": "true"},
    )


def storage_remove(object_paths: list[str]) -> None:
    if not object_paths:
        return
    storage_bucket().remove(object_paths)


def object_key_from_public_url(image_url: str) -> str:
    """Extract storage object key (path within bucket) from a public object URL."""
    parsed = urlparse(str(image_url))
    path = unquote(parsed.path)
    marker = "/object/public/"
    idx = path.find(marker)
    if idx == -1:
        raise ValueError("URL is not a Supabase storage public object URL")
    rest = path[idx + len(marker):]
    parts = rest.split("/", 1)
    if len(parts) != 2:
        raise ValueError("Invalid public URL path")
    bucket_id, key = parts[0], parts[1]
    if bucket_id != os.getenv("SUPABASE_BUCKET", "archshare-images"):
        raise ValueError("URL does not belong to configured bucket")
    if not key:
        raise ValueError("Missing object path")
    return key


def map_storage_error(exc: StorageException) -> str:
    args = getattr(exc, "args", ())
    if args and isinstance(args[0], dict):
        return str(args[0].get("message", args[0]))
    return str(exc)
