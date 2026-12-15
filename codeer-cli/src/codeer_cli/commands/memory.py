from __future__ import annotations

import json
from pathlib import Path

from .. import memory as memory_mod
from ._util import log, print_json, write_json


def register(subparsers):
    m = subparsers.add_parser(
        "memory",
        help="Read customers' memory (Markdown notebooks kept by Agents with the Memory tool). Read-only.",
    )
    sub = m.add_subparsers(dest="action", required=True)

    p = sub.add_parser(
        "list",
        help="List customers with memory, most recently updated first, with file names and sizes but no text.",
    )
    p.add_argument("--search", default=None,
                   help="Match a customer's name, alias, email, external user id or any memory text.")
    p.add_argument("--history-id", type=int, default=None,
                   help="Only the customers who took part in this conversation History.")
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--offset", type=int, default=0)
    p.add_argument("--out", default=None, help="Write the listed rows to this JSON file.")
    p.set_defaults(func=run_list)

    p = sub.add_parser("get", help="Print one customer's memory files with their text, MEMORY.md first.")
    p.add_argument("client_user_id")
    p.add_argument("--file", default=None, help="Only this file, for example MEMORY.md.")
    p.add_argument("--out", default=None, help="Write the result to this JSON file instead of printing the text.")
    p.set_defaults(func=run_get)

    p = sub.add_parser(
        "export",
        help="Write many customers' memory files to a directory for analysis: DIR/<client_user_id>/<file>.",
    )
    p.add_argument("--dir", required=True, help="Directory to write; DIR/index.json lists the customers.")
    p.add_argument("--search", default=None, help="Same filter as `memory list --search`.")
    p.add_argument("--history-id", type=int, default=None, help="Same filter as `memory list --history-id`.")
    p.add_argument("--max-clients", type=int, default=200,
                   help="Stop after this many customers (default: 200; raise deliberately).")
    p.set_defaults(func=run_export)


def _summary(row: dict) -> dict:
    return {
        "client_user_id": row.get("client_user_id"),
        "name": row.get("name") or row.get("alias"),
        "external_user_id": row.get("external_user_id"),
        "updated_at": row.get("updated_at"),
        "files": [{"name": f.get("name"), "chars": f.get("chars")} for f in row.get("files") or []],
    }


def run_list(args, client) -> int:
    page = memory_mod.list_page(
        client, search=args.search, history_id=args.history_id, limit=args.limit, offset=args.offset
    )
    write_json(args.out, page["clients"])
    print_json({"total": page["total"], "offset": args.offset, "clients": [_summary(r) for r in page["clients"]]})
    return 0


def run_get(args, client) -> int:
    result = memory_mod.get(client, args.client_user_id)
    files = result.get("files") or []
    if args.file:
        files = [f for f in files if f.get("name") == args.file]
        if not files:
            log(f"error: {args.client_user_id} has no memory file named {args.file!r}")
            return 1
    result = {**result, "files": files}
    if args.out:
        write_json(args.out, result)
        print_json({**_summary({**result, "files": [
            {"name": f.get("name"), "chars": len(f.get("content") or "")} for f in files
        ]}), "out": args.out})
        return 0
    print_json(result)
    return 0


def _safe_file_name(name: str) -> str:
    # Codeer only accepts names like `MEMORY.md`; refuse anything that could leave the directory.
    if not name or "/" in name or "\\" in name or name.startswith(".") or ".." in name:
        raise ValueError(f"unexpected memory file name: {name!r}")
    return name


def run_export(args, client) -> int:
    rows = memory_mod.list_all(
        client, search=args.search, history_id=args.history_id, max_clients=args.max_clients
    )
    root = Path(args.dir)
    root.mkdir(parents=True, exist_ok=True)
    index = []
    file_count = 0
    total_chars = 0
    for row in rows:
        client_user_id = str(row["client_user_id"])
        result = memory_mod.get(client, client_user_id)
        folder = root / _safe_file_name(client_user_id)
        folder.mkdir(parents=True, exist_ok=True)
        files = []
        for f in result.get("files") or []:
            content = f.get("content") or ""
            (folder / _safe_file_name(f["name"])).write_text(content)
            files.append({"name": f["name"], "chars": len(content), "updated_at": f.get("updated_at")})
            file_count += 1
            total_chars += len(content)
        index.append({**_summary(row), "files": files})
    (root / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n")
    print_json({"dir": str(root), "clients": len(index), "files": file_count, "chars": total_chars})
    return 0
