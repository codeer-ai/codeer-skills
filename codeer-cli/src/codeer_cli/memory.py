"""Read customers' memory: the Markdown notebooks Agents with the Memory tool keep.

Codeer serves these routes to Codeer Copilot only, in the workspace of the
user's current page, with the same limits as the CRM memory editor. Memory is
read-only here; Agents and staff in CRM change it.
"""

from __future__ import annotations

import builtins
from typing import Any, Optional

from .client import CodeerClient

PAGE_SIZE = 200


def list_page(
    client: CodeerClient,
    *,
    search: Optional[str] = None,
    history_id: Optional[int] = None,
    limit: int = 50,
    offset: int = 0,
) -> dict[str, Any]:
    """One page of customers with memory, most recently updated first, without file contents.

    Returns ``{"clients": [...], "total": N}``.
    """
    params: dict[str, Any] = {"limit": limit, "offset": offset}
    if search:
        params["search"] = search
    if history_id is not None:
        params["history_id"] = history_id
    envelope = client.get("/external/client-users/memory", params=params, unwrap=False)
    if not isinstance(envelope, dict) or not isinstance(envelope.get("data"), builtins.list):
        raise ValueError("Memory list response must contain a data list")
    pagination = envelope.get("pagination") or {}
    return {"clients": envelope["data"], "total": pagination.get("total_records", len(envelope["data"]))}


def list_all(
    client: CodeerClient,
    *,
    search: Optional[str] = None,
    history_id: Optional[int] = None,
    max_clients: Optional[int] = None,
) -> builtins.list[dict]:
    """Every customer with memory matching the filters, paging until done or ``max_clients``."""
    clients: builtins.list[dict] = []
    seen: set[str] = set()
    offset = 0
    while max_clients is None or len(clients) < max_clients:
        page = list_page(client, search=search, history_id=history_id, limit=PAGE_SIZE, offset=offset)
        rows = page["clients"]
        for row in rows:
            # A customer whose notes change while paging can move to an earlier page; keep one copy.
            if row["client_user_id"] not in seen:
                seen.add(row["client_user_id"])
                clients.append(row)
        offset += len(rows)
        if not rows or offset >= page["total"]:
            break
    return clients if max_clients is None else clients[:max_clients]


def get(client: CodeerClient, client_user_id: str) -> dict:
    """One customer's memory files with contents, ``MEMORY.md`` first."""
    return client.get(f"/external/client-users/{client_user_id}/memory")
