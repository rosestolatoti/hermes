import argparse
import http.server
import importlib
import json
import os
import re
import socketserver
import sys
import textwrap
import threading
import time
from pathlib import Path


REPO = "/home/fabiorjvr/.hermes/hermes-agent"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class ReuseTCPServer(socketserver.TCPServer):
    allow_reuse_address = True


def write_fixture(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    html = textwrap.dedent(
        """
        <!doctype html>
        <html lang="pt-BR">
          <head>
            <meta charset="utf-8" />
            <title>Fabricio Browser Step 5</title>
          </head>
          <body>
            <h1>Fabricio Browser Step 5</h1>
            <label for="nome">Nome</label>
            <input id="nome" aria-label="Nome" />
            <button
              id="aplicar"
              aria-label="Aplicar"
              onclick="const v=document.getElementById('nome').value;document.getElementById('status').textContent=v||'vazio';console.log('status:'+(v||'vazio'));"
            >
              Aplicar
            </button>
            <p id="status">vazio</p>
            <script>console.log('page-loaded');</script>
          </body>
        </html>
        """
    ).strip()
    (root / "index.html").write_text(html, encoding="utf-8")
    return root


def start_server(webroot: Path):
    handler = lambda *args, **kwargs: QuietHandler(*args, directory=str(webroot), **kwargs)
    httpd = ReuseTCPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, thread


def parse_snapshot_ref(snapshot: str, label: str) -> str | None:
    patterns = [
        rf'"{re.escape(label)}"[^\n]*\[ref=(e\d+)\]',
        rf"{re.escape(label)}[^\n]*\[ref=(e\d+)\]",
    ]
    for pattern in patterns:
        match = re.search(pattern, snapshot)
        if match:
            return f"@{match.group(1)}"
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--home", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    sys.path.insert(0, REPO)
    os.environ["HERMES_HOME"] = args.home

    fixture_root = Path("/home/fabiorjvr/.hermes/browser-step5-fixture")
    write_fixture(fixture_root)
    httpd, _thread = start_server(fixture_root)
    port = httpd.server_address[1]
    local_url = f"http://127.0.0.1:{port}/"

    import tools.browser_tool as browser_tool

    browser_tool = importlib.reload(browser_tool)
    results = {
        "home": args.home,
        "local_url": local_url,
        "tests": [],
        "overall_ok": False,
    }

    def record(name: str, ok: bool, started: float, details=None):
        results["tests"].append(
            {
                "name": name,
                "ok": ok,
                "elapsed_s": round(time.perf_counter() - started, 3),
                "details": details or {},
            }
        )

    try:
        t = time.perf_counter()
        requirements_ok = browser_tool.check_browser_requirements()
        record("requirements", requirements_ok, t, {"value": requirements_ok})

        t = time.perf_counter()
        nav_public = json.loads(browser_tool.browser_navigate("https://example.com", task_id="step5_public"))
        record(
            "public_navigate",
            nav_public.get("success") and "Example Domain" in (nav_public.get("title") or ""),
            t,
            nav_public,
        )

        t = time.perf_counter()
        snap_public = json.loads(browser_tool.browser_snapshot(full=True, task_id="step5_public"))
        record(
            "public_snapshot",
            snap_public.get("success") and "Example Domain" in (snap_public.get("snapshot") or ""),
            t,
            {
                "success": snap_public.get("success"),
                "element_count": snap_public.get("element_count"),
                "snapshot_excerpt": (snap_public.get("snapshot") or "")[:400],
            },
        )

        t = time.perf_counter()
        eval_public = json.loads(browser_tool.browser_console(expression="document.title", task_id="step5_public"))
        record(
            "public_eval_title",
            eval_public.get("success") and eval_public.get("result") == "Example Domain",
            t,
            eval_public,
        )

        t = time.perf_counter()
        nav_local = json.loads(browser_tool.browser_navigate(local_url, task_id="step5_local"))
        record(
            "local_navigate",
            nav_local.get("success") and "Fabricio Browser Step 5" in (nav_local.get("title") or ""),
            t,
            nav_local,
        )

        t = time.perf_counter()
        snap_local = json.loads(browser_tool.browser_snapshot(full=True, task_id="step5_local"))
        snapshot_text = snap_local.get("snapshot") or ""
        input_ref = parse_snapshot_ref(snapshot_text, "Nome")
        button_ref = parse_snapshot_ref(snapshot_text, "Aplicar")
        record(
            "local_snapshot",
            snap_local.get("success")
            and "Fabricio Browser Step 5" in snapshot_text
            and bool(input_ref)
            and bool(button_ref),
            t,
            {
                "success": snap_local.get("success"),
                "element_count": snap_local.get("element_count"),
                "input_ref": input_ref,
                "button_ref": button_ref,
                "snapshot_excerpt": snapshot_text[:600],
            },
        )

        t = time.perf_counter()
        type_res = json.loads(browser_tool.browser_type(input_ref or "@missing", "Fabio", task_id="step5_local"))
        click_res = json.loads(browser_tool.browser_click(button_ref or "@missing", task_id="step5_local"))
        eval_status = json.loads(
            browser_tool.browser_console(
                expression="document.getElementById('status').textContent",
                task_id="step5_local",
            )
        )
        record(
            "local_interaction",
            type_res.get("success")
            and click_res.get("success")
            and eval_status.get("success")
            and eval_status.get("result") == "Fabio",
            t,
            {
                "type": type_res,
                "click": click_res,
                "eval_status": eval_status,
            },
        )

        t = time.perf_counter()
        console_res = json.loads(browser_tool.browser_console(task_id="step5_local"))
        console_texts = " | ".join(msg.get("text", "") for msg in console_res.get("console_messages", []))
        record(
            "local_console",
            console_res.get("success")
            and "page-loaded" in console_texts
            and "status:Fabio" in console_texts
            and not console_res.get("js_errors"),
            t,
            {
                "success": console_res.get("success"),
                "total_messages": console_res.get("total_messages"),
                "total_errors": console_res.get("total_errors"),
                "console_texts": console_texts,
                "js_errors": console_res.get("js_errors", []),
            },
        )

        results["overall_ok"] = all(test["ok"] for test in results["tests"])
        Path(args.out).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        return 0 if results["overall_ok"] else 1
    finally:
        try:
            browser_tool.cleanup_all_browsers()
        except Exception:
            pass
        httpd.shutdown()
        httpd.server_close()


if __name__ == "__main__":
    raise SystemExit(main())
