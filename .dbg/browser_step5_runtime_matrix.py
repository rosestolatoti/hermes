import argparse
import importlib
import json
import os
import socketserver
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


REPO = "/home/fabiorjvr/.hermes/hermes-agent"


class RuntimeHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send(self, status, body, content_type="text/html; charset=utf-8", headers=None):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        if headers:
            for key, value in headers.items():
                self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self._send(
                200,
                """
                <!doctype html>
                <html lang="pt-BR">
                  <head><meta charset="utf-8" /><title>Matrix Home</title></head>
                  <body>
                    <h1>Matrix Home</h1>
                    <a href="/target-a">Target A</a>
                    <a href="/target-b">Target B</a>
                  </body>
                </html>
                """.strip(),
            )
            return

        if self.path == "/form":
            self._send(
                200,
                """
                <!doctype html>
                <html lang="pt-BR">
                  <head><meta charset="utf-8" /><title>Form Page</title></head>
                  <body>
                    <h1>Form Page</h1>
                    <label for="nome">Nome</label>
                    <input id="nome" aria-label="Nome" />
                    <button id="aplicar" aria-label="Aplicar"
                      onclick="const v=document.getElementById('nome').value;document.getElementById('status').textContent=v||'vazio';console.log('status:'+(v||'vazio'));"
                    >Aplicar</button>
                    <p id="status">vazio</p>
                    <script>console.log('page-loaded');</script>
                  </body>
                </html>
                """.strip(),
            )
            return

        if self.path == "/redirect":
            self.send_response(302)
            self.send_header("Location", "/final")
            self.end_headers()
            return

        if self.path == "/final":
            self._send(
                200,
                """
                <!doctype html>
                <html><head><title>Redirect Final</title></head>
                <body><h1>Redirect Final</h1></body></html>
                """.strip(),
            )
            return

        if self.path == "/dynamic":
            self._send(
                200,
                """
                <!doctype html>
                <html lang="pt-BR">
                  <head><meta charset="utf-8" /><title>Dynamic Loading</title></head>
                  <body>
                    <h1 id="title">Carregando</h1>
                    <p id="status">aguardando</p>
                    <script>
                      setTimeout(() => {
                        document.title = 'Dynamic Ready';
                        document.getElementById('title').textContent = 'Dynamic Ready';
                        document.getElementById('status').textContent = 'ready';
                        console.log('dynamic-ready');
                      }, 1200);
                    </script>
                  </body>
                </html>
                """.strip(),
            )
            return

        if self.path == "/js-error":
            self._send(
                200,
                """
                <!doctype html>
                <html><head><title>JS Error</title></head>
                <body>
                  <h1>JS Error</h1>
                  <script>
                    console.log('js-error-page');
                    setTimeout(() => {
                      console.error('boom-console');
                      throw new Error('boom-error');
                    }, 200);
                  </script>
                </body></html>
                """.strip(),
            )
            return

        if self.path == "/iframe":
            self._send(
                200,
                """
                <!doctype html>
                <html><head><title>Iframe Host</title></head>
                <body>
                  <h1>Iframe Host</h1>
                  <iframe title="Inner Frame" src="/iframe-inner"></iframe>
                </body></html>
                """.strip(),
            )
            return

        if self.path == "/iframe-inner":
            self._send(
                200,
                """
                <!doctype html>
                <html><head><title>Iframe Inner</title></head>
                <body><p>Iframe Inner Content</p></body></html>
                """.strip(),
            )
            return

        if self.path == "/target-a":
            self._send(200, "<!doctype html><html><head><title>Target A</title></head><body><h1>Target A</h1></body></html>")
            return

        if self.path == "/target-b":
            self._send(200, "<!doctype html><html><head><title>Target B</title></head><body><h1>Target B</h1></body></html>")
            return

        if self.path == "/404":
            self._send(404, "<!doctype html><html><head><title>Missing</title></head><body><h1>Missing</h1></body></html>")
            return

        if self.path == "/500":
            self._send(500, "<!doctype html><html><head><title>Server Error</title></head><body><h1>Server Error</h1></body></html>")
            return

        if self.path == "/slow":
            time.sleep(6)
            self._send(200, "<!doctype html><html><head><title>Slow Page</title></head><body><h1>Slow Page</h1></body></html>")
            return

        self._send(404, "<!doctype html><html><head><title>Not Found</title></head><body>Not Found</body></html>")


def parse_ref(snapshot: str, label: str) -> str | None:
    import re

    patterns = [
        rf'"{re.escape(label)}"[^\n]*\[ref=(e\d+)\]',
        rf"{re.escape(label)}[^\n]*\[ref=(e\d+)\]",
    ]
    for pattern in patterns:
        match = re.search(pattern, snapshot)
        if match:
            return f"@{match.group(1)}"
    return None


def command_result(command, cwd, env=None):
    started = time.perf_counter()
    proc = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True)
    return {
        "ok": proc.returncode == 0,
        "returncode": proc.returncode,
        "elapsed_s": round(time.perf_counter() - started, 3),
        "stdout": proc.stdout[:3000],
        "stderr": proc.stderr[:3000],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--home", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    sys.path.insert(0, REPO)
    os.environ["HERMES_HOME"] = args.home

    server = ThreadingHTTPServer(("127.0.0.1", 0), RuntimeHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"

    results = {"home": args.home, "base_url": base, "infra": [], "integration": [], "overall_ok": False}

    def add(section, name, ok, started, details=None):
        results[section].append(
            {
                "name": name,
                "ok": ok,
                "elapsed_s": round(time.perf_counter() - started, 3),
                "details": details or {},
            }
        )

    try:
        chrome_version = command_result(["google-chrome", "--version"], cwd=REPO)
        results["infra"].append({"name": "chrome_version", "ok": chrome_version["ok"], "elapsed_s": chrome_version["elapsed_s"], "details": chrome_version})

        t = time.perf_counter()
        chrome_dump = command_result(
            ["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--dump-dom", "https://example.com"],
            cwd=REPO,
        )
        add(
            "infra",
            "chrome_headless_no_sandbox",
            chrome_dump["ok"] and "Example Domain" in (chrome_dump["stdout"] + chrome_dump["stderr"]),
            t,
            chrome_dump,
        )

        agent_version = command_result(["./node_modules/.bin/agent-browser", "--version"], cwd=REPO)
        results["infra"].append({"name": "agent_browser_version", "ok": agent_version["ok"], "elapsed_s": agent_version["elapsed_s"], "details": agent_version})

        socket_ok = "/home/fabiorjvr/.hermes/.dbg/cli-socket-ok"
        Path(socket_ok).mkdir(parents=True, exist_ok=True)
        env_ok = {**os.environ, "AGENT_BROWSER_ARGS": "--no-sandbox", "AGENT_BROWSER_SOCKET_DIR": socket_ok}
        t = time.perf_counter()
        cli_ok = command_result(
            ["./node_modules/.bin/agent-browser", "--session", "cli-ok", "--json", "open", "https://example.com"],
            cwd=REPO,
            env=env_ok,
        )
        add("infra", "agent_browser_cli_open_with_no_sandbox", cli_ok["ok"] and '"success":true' in (cli_ok["stdout"] + cli_ok["stderr"]).replace(" ", ""), t, cli_ok)

        socket_fail = "/home/fabiorjvr/.hermes/.dbg/cli-socket-fail"
        Path(socket_fail).mkdir(parents=True, exist_ok=True)
        env_fail = {**os.environ, "AGENT_BROWSER_SOCKET_DIR": socket_fail}
        t = time.perf_counter()
        cli_fail = command_result(
            ["./node_modules/.bin/agent-browser", "--session", "cli-fail", "--json", "open", "https://example.com"],
            cwd=REPO,
            env=env_fail,
        )
        add(
            "infra",
            "agent_browser_cli_fails_without_no_sandbox",
            (not cli_fail["ok"]) and ("no-sandbox" in (cli_fail["stdout"] + cli_fail["stderr"]).lower() or "suid sandbox" in (cli_fail["stdout"] + cli_fail["stderr"]).lower()),
            t,
            cli_fail,
        )

        import tools.browser_tool as browser_tool

        browser_tool = importlib.reload(browser_tool)

        t = time.perf_counter()
        req_ok = browser_tool.check_browser_requirements()
        add("integration", "requirements", req_ok is True, t, {"value": req_ok})

        t = time.perf_counter()
        nav_public = json.loads(browser_tool.browser_navigate("https://example.com", task_id="m_public"))
        add("integration", "public_navigate", nav_public.get("success") and "Example Domain" in (nav_public.get("title") or ""), t, nav_public)

        t = time.perf_counter()
        nav_redirect = json.loads(browser_tool.browser_navigate(base + "/redirect", task_id="m_redirect"))
        add("integration", "redirect", nav_redirect.get("success") and nav_redirect.get("title") == "Redirect Final" and nav_redirect.get("url", "").endswith("/final"), t, nav_redirect)

        t = time.perf_counter()
        nav_dynamic = json.loads(browser_tool.browser_navigate(base + "/dynamic", task_id="m_dynamic"))
        time.sleep(1.6)
        snap_dynamic = json.loads(browser_tool.browser_snapshot(full=True, task_id="m_dynamic"))
        console_dynamic = json.loads(browser_tool.browser_console(task_id="m_dynamic"))
        dynamic_text = (snap_dynamic.get("snapshot") or "") + " | " + " | ".join(msg.get("text", "") for msg in console_dynamic.get("console_messages", []))
        add("integration", "dynamic_page", nav_dynamic.get("success") and "Dynamic Ready" in dynamic_text and "dynamic-ready" in dynamic_text, t, {"navigate": nav_dynamic, "snapshot": snap_dynamic, "console": console_dynamic})

        t = time.perf_counter()
        nav_form = json.loads(browser_tool.browser_navigate(base + "/form", task_id="m_form"))
        snap_form = json.loads(browser_tool.browser_snapshot(full=True, task_id="m_form"))
        input_ref = parse_ref(snap_form.get("snapshot", ""), "Nome")
        button_ref = parse_ref(snap_form.get("snapshot", ""), "Aplicar")
        type_res = json.loads(browser_tool.browser_type(input_ref or "@missing", 'Fabio "Quoted"', task_id="m_form"))
        click_res = json.loads(browser_tool.browser_click(button_ref or "@missing", task_id="m_form"))
        eval_form = json.loads(browser_tool.browser_console(expression="document.getElementById('status').textContent", task_id="m_form"))
        add("integration", "form_interaction", nav_form.get("success") and bool(input_ref) and bool(button_ref) and type_res.get("success") and click_res.get("success") and eval_form.get("result") == 'Fabio "Quoted"', t, {"navigate": nav_form, "snapshot": snap_form, "type": type_res, "click": click_res, "eval": eval_form})

        t = time.perf_counter()
        nav_links = json.loads(browser_tool.browser_navigate(base + "/", task_id="m_links"))
        click_link = json.loads(browser_tool.browser_click("@e2", task_id="m_links"))
        eval_link = json.loads(browser_tool.browser_console(expression="document.title", task_id="m_links"))
        add("integration", "link_navigation", nav_links.get("success") and click_link.get("success") and eval_link.get("result") == "Target A", t, {"navigate": nav_links, "click": click_link, "eval": eval_link})

        t = time.perf_counter()
        nav_js_error = json.loads(browser_tool.browser_navigate(base + "/js-error", task_id="m_js_error"))
        time.sleep(0.8)
        console_error = json.loads(browser_tool.browser_console(task_id="m_js_error"))
        console_texts = " | ".join(msg.get("text", "") for msg in console_error.get("console_messages", []))
        error_texts = " | ".join(err.get("message", "") for err in console_error.get("js_errors", []))
        add("integration", "console_and_js_errors", nav_js_error.get("success") and "js-error-page" in console_texts and "boom-console" in console_texts and "boom-error" in error_texts, t, {"navigate": nav_js_error, "console": console_error})

        t = time.perf_counter()
        nav_iframe = json.loads(browser_tool.browser_navigate(base + "/iframe", task_id="m_iframe"))
        snap_iframe = json.loads(browser_tool.browser_snapshot(full=True, task_id="m_iframe"))
        iframe_text = snap_iframe.get("snapshot") or ""
        add("integration", "iframe_page", nav_iframe.get("success") and ("Iframe Host" in iframe_text or "Inner Frame" in iframe_text or "Iframe Inner Content" in iframe_text), t, {"navigate": nav_iframe, "snapshot": snap_iframe})

        t = time.perf_counter()
        nav_404 = json.loads(browser_tool.browser_navigate(base + "/404", task_id="m_404"))
        add("integration", "http_404", nav_404.get("success") and nav_404.get("title") == "Missing", t, nav_404)

        t = time.perf_counter()
        nav_500 = json.loads(browser_tool.browser_navigate(base + "/500", task_id="m_500"))
        add("integration", "http_500", nav_500.get("success") and nav_500.get("title") == "Server Error", t, nav_500)

        t = time.perf_counter()
        dns_fail = json.loads(browser_tool.browser_navigate("https://naoexiste12345.invalid", task_id="m_dns"))
        add("integration", "dns_failure", (not dns_fail.get("success")) and ("ERR_NAME_NOT_RESOLVED" in dns_fail.get("error", "") or "Name or service not known" in dns_fail.get("error", "") or "DNS" in dns_fail.get("error", "")), t, dns_fail)

        t = time.perf_counter()
        timeout_res = browser_tool._run_browser_command("m_timeout", "open", [base + "/slow"], timeout=2)
        add("integration", "timeout", (not timeout_res.get("success")) and "timed out" in timeout_res.get("error", "").lower(), t, timeout_res)

        t = time.perf_counter()
        nav_a = json.loads(browser_tool.browser_navigate(base + "/target-a", task_id="m_iso_a"))
        nav_b = json.loads(browser_tool.browser_navigate(base + "/target-b", task_id="m_iso_b"))
        title_a = json.loads(browser_tool.browser_console(expression="document.title", task_id="m_iso_a"))
        title_b = json.loads(browser_tool.browser_console(expression="document.title", task_id="m_iso_b"))
        add("integration", "multi_session_isolation", nav_a.get("success") and nav_b.get("success") and title_a.get("result") == "Target A" and title_b.get("result") == "Target B", t, {"nav_a": nav_a, "nav_b": nav_b, "title_a": title_a, "title_b": title_b})

        t = time.perf_counter()
        nav_reuse_1 = json.loads(browser_tool.browser_navigate(base + "/target-a", task_id="m_reuse"))
        nav_reuse_2 = json.loads(browser_tool.browser_navigate(base + "/target-b", task_id="m_reuse"))
        title_reuse = json.loads(browser_tool.browser_console(expression="document.title", task_id="m_reuse"))
        add("integration", "session_reuse_latest_page", nav_reuse_1.get("success") and nav_reuse_2.get("success") and title_reuse.get("result") == "Target B", t, {"first": nav_reuse_1, "second": nav_reuse_2, "title": title_reuse})

        t = time.perf_counter()
        screenshot_path = Path("/home/fabiorjvr/.hermes/.dbg/runtime-matrix-shot.png")
        screen = browser_tool._run_browser_command("m_shot", "screenshot", [str(screenshot_path)], timeout=30)
        add("integration", "screenshot", screen.get("success") and screenshot_path.exists() and screenshot_path.stat().st_size > 1024, t, {"result": screen, "path": str(screenshot_path), "size": screenshot_path.stat().st_size if screenshot_path.exists() else 0})

        all_entries = results["infra"] + results["integration"]
        results["overall_ok"] = all(item["ok"] for item in all_entries)
        Path(args.out).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        return 0 if results["overall_ok"] else 1
    finally:
        try:
            import tools.browser_tool as browser_tool
            browser_tool.cleanup_all_browsers()
        except Exception:
            pass
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    raise SystemExit(main())
