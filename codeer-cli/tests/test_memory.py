from __future__ import annotations

import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx

from codeer_cli import cli
from codeer_cli.client import CodeerClient

AMY = "11111111-1111-1111-1111-111111111111"
BEN = "22222222-2222-2222-2222-222222222222"

FILES = {
    AMY: [
        {"name": "MEMORY.md", "content": "- 高二，想考日檢 N3\n", "updated_at": "2026-12-15T08:00:00Z"},
        {"name": "grammar.md", "content": "- 助詞常錯\n", "updated_at": "2026-12-14T08:00:00Z"},
    ],
    BEN: [{"name": "MEMORY.md", "content": "- 準備 TOEIC\n", "updated_at": "2026-12-10T08:00:00Z"}],
}


def _summary(client_user_id: str, name: str) -> dict:
    return {
        "client_user_id": client_user_id,
        "name": name,
        "alias": None,
        "external_user_id": f"line-{name.lower()}",
        "updated_at": FILES[client_user_id][0]["updated_at"],
        "files": [
            {"name": f["name"], "chars": len(f["content"]), "updated_at": f["updated_at"]}
            for f in FILES[client_user_id]
        ],
    }


class FakeCodeer:
    """Serves the two Copilot memory routes the way Codeer does, recording each request."""

    def __init__(self, customers: list[tuple[str, str]], *, page_size: int = 200, files=FILES) -> None:
        self.customers = customers
        self.page_size = page_size
        self.files = files
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        path = request.url.path
        if path.endswith("/external/client-users/memory"):
            offset = int(request.url.params.get("offset", 0))
            limit = min(int(request.url.params.get("limit", 50)), self.page_size)
            rows = [_summary(cid, name) for cid, name in self.customers]
            body = {
                "error_code": 0,
                "data": rows[offset : offset + limit],
                "pagination": {"limit": limit, "offset": offset, "total_records": len(rows)},
            }
        else:
            client_user_id = path.split("/")[-2]
            if client_user_id not in self.files:
                return httpx.Response(404, json={"message": "Resource not found in external API workspace"})
            body = {
                "error_code": 0,
                "data": {
                    "client_user_id": client_user_id,
                    "name": "x",
                    "alias": None,
                    "external_user_id": "x",
                    "files": self.files[client_user_id],
                }
            }
        return httpx.Response(200, json=body)


def _client(handler: FakeCodeer) -> CodeerClient:
    client = CodeerClient(base_url="https://api.codeer.ai", api_key="test-key")
    headers = dict(client._client.headers)
    client._client.close()
    client._client = httpx.Client(base_url=client.base_url, headers=headers, transport=httpx.MockTransport(handler))
    return client


def _run(handler: FakeCodeer, *argv: str) -> tuple[int, str, str]:
    stdout, stderr = StringIO(), StringIO()
    with (
        patch.object(cli.CodeerClient, "from_env", return_value=_client(handler)),
        redirect_stdout(stdout),
        redirect_stderr(stderr),
    ):
        code = cli.main(["--outside-project", *argv])
    return code, stdout.getvalue(), stderr.getvalue()


class MemoryCommandTests(unittest.TestCase):
    def test_list_shows_customers_and_file_sizes_without_text(self) -> None:
        handler = FakeCodeer([(AMY, "Amy"), (BEN, "Ben")])
        code, out, _ = _run(handler, "memory", "list", "--search", "N3", "--history-id", "42", "--limit", "10")

        self.assertEqual(code, 0)
        params = handler.requests[0].url.params
        self.assertEqual(
            (params["search"], params["history_id"], params["limit"], params["offset"]), ("N3", "42", "10", "0")
        )
        listed = json.loads(out)
        self.assertEqual(listed["total"], 2)
        self.assertEqual(listed["clients"][0]["name"], "Amy")
        self.assertEqual(
            listed["clients"][0]["files"],
            [{"name": f["name"], "chars": len(f["content"])} for f in FILES[AMY]],
        )
        self.assertNotIn("日檢", out)

    def test_get_prints_the_text_or_one_file(self) -> None:
        handler = FakeCodeer([(AMY, "Amy")])
        code, out, _ = _run(handler, "memory", "get", AMY)
        self.assertEqual(code, 0)
        self.assertEqual(handler.requests[0].url.path, f"/api/v1/external/client-users/{AMY}/memory")
        self.assertEqual([f["content"] for f in json.loads(out)["files"]], ["- 高二，想考日檢 N3\n", "- 助詞常錯\n"])

        code, out, _ = _run(handler, "memory", "get", AMY, "--file", "grammar.md")
        self.assertEqual([f["name"] for f in json.loads(out)["files"]], ["grammar.md"])

        code, out, err = _run(handler, "memory", "get", AMY, "--file", "missing.md")
        self.assertEqual(code, 1)
        self.assertIn("missing.md", err)
        self.assertEqual(out, "")

    def test_export_writes_every_customer_across_pages(self) -> None:
        handler = FakeCodeer([(AMY, "Amy"), (BEN, "Ben")], page_size=1)
        with TemporaryDirectory() as directory:
            code, out, _ = _run(handler, "memory", "export", "--dir", directory)
            root = Path(directory)
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out), {"dir": directory, "clients": 2, "files": 3, "chars": sum(len(f["content"]) for fs in FILES.values() for f in fs)})
            self.assertEqual((root / AMY / "grammar.md").read_text(), "- 助詞常錯\n")
            self.assertEqual((root / BEN / "MEMORY.md").read_text(), "- 準備 TOEIC\n")
            index = json.loads((root / "index.json").read_text())
            self.assertEqual([row["name"] for row in index], ["Amy", "Ben"])
            self.assertEqual([f["name"] for f in index[0]["files"]], ["MEMORY.md", "grammar.md"])

    def test_export_stops_at_max_clients(self) -> None:
        handler = FakeCodeer([(AMY, "Amy"), (BEN, "Ben")])
        with TemporaryDirectory() as directory:
            code, out, _ = _run(handler, "memory", "export", "--dir", directory, "--max-clients", "1")
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)["clients"], 1)
            self.assertFalse((Path(directory) / BEN).exists())

    def test_export_refuses_a_file_name_that_leaves_the_directory(self) -> None:
        files = {AMY: [{"name": "../escape.md", "content": "x", "updated_at": "2026-12-15T08:00:00Z"}]}
        handler = FakeCodeer([(AMY, "Amy")], files=files)
        with TemporaryDirectory() as directory:
            code, _, err = _run(handler, "memory", "export", "--dir", str(Path(directory) / "out"))
            self.assertNotEqual(code, 0)
            self.assertIn("unexpected memory file name", err)
            self.assertFalse((Path(directory) / "escape.md").exists())

    def test_reports_a_refusal_from_codeer(self) -> None:
        def refuse(request: httpx.Request) -> httpx.Response:
            return httpx.Response(403, json={"message": "Client user identity is masked"})

        stdout, stderr = StringIO(), StringIO()
        client = CodeerClient(base_url="https://api.codeer.ai", api_key="test-key")
        client._client = httpx.Client(base_url=client.base_url, transport=httpx.MockTransport(refuse))
        with (
            patch.object(cli.CodeerClient, "from_env", return_value=client),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            code = cli.main(["--outside-project", "memory", "list"])
        self.assertNotEqual(code, 0)
        self.assertIn("identity is masked", stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
