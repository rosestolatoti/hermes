"""Regression tests for sandbox launch retry in browser_tool."""

import os

from tools import browser_tool as bt


class _FakeProc:
    def __init__(self, stdout_fd, stderr_fd, env, command):
        self.returncode = 0
        self._stdout_fd = stdout_fd
        self._stderr_fd = stderr_fd
        self._env = env
        self._command = command

    def wait(self, timeout=None):
        sandbox_flags = self._env.get("AGENT_BROWSER_ARGS", "")
        if "--no-sandbox" in sandbox_flags:
            payload = '{"success": true, "data": {"title": "Example Domain", "url": "https://example.com/"}}'
            os.write(self._stdout_fd, payload.encode())
            return

        error = (
            "Auto-launch failed: Chrome exited early without writing DevToolsActivePort\n"
            "The SUID sandbox helper binary was found, but is not configured correctly.\n"
            'Hint: try --args "--no-sandbox"'
        )
        os.write(self._stderr_fd, error.encode())

    def kill(self):
        return None


class _FakeProcDnsFailure:
    def __init__(self, stdout_fd, stderr_fd, env, command):
        self.returncode = 1
        self._stderr_fd = stderr_fd

    def wait(self, timeout=None):
        os.write(self._stderr_fd, b"net::ERR_NAME_NOT_RESOLVED")

    def kill(self):
        return None


def _common_patches(monkeypatch, tmp_path, popen_factory):
    monkeypatch.setattr(bt, "_find_agent_browser", lambda: "/usr/bin/agent-browser")
    monkeypatch.setattr(bt, "_requires_real_termux_browser_install", lambda _: False)
    monkeypatch.setattr(bt, "_is_local_mode", lambda: False)
    monkeypatch.setattr(bt, "_chromium_installed", lambda: True)
    monkeypatch.setattr(bt, "_get_browser_engine", lambda: "chrome")
    monkeypatch.setattr(bt, "_is_camofox_mode", lambda: False)
    monkeypatch.setattr(bt, "_lightpanda_fallback_reason", lambda *args, **kwargs: None)
    monkeypatch.setattr(bt, "_merge_browser_path", lambda path: path)
    monkeypatch.setattr(bt, "_socket_safe_tmpdir", lambda: str(tmp_path))
    monkeypatch.setattr(bt, "_write_owner_pid", lambda *args, **kwargs: None)
    monkeypatch.setattr(bt, "_running_in_docker", lambda: False)
    monkeypatch.setattr(bt, "_get_command_timeout", lambda: 5)
    monkeypatch.setattr(bt, "_get_session_info", lambda task_id: {"session_name": f"s_{task_id}", "cdp_url": None})
    monkeypatch.setattr(bt, "_copy_fallback_warning", lambda response, result: response)
    monkeypatch.delenv("AGENT_BROWSER_ARGS", raising=False)
    monkeypatch.delenv("AGENT_BROWSER_CHROME_FLAGS", raising=False)
    monkeypatch.setattr(bt.subprocess, "Popen", popen_factory)


def test_retries_with_no_sandbox_when_launch_error_requests_it(monkeypatch, tmp_path):
    calls = []

    def fake_popen(cmd, stdout=None, stderr=None, stdin=None, env=None, **kwargs):
        calls.append({"cmd": cmd, "args": env.get("AGENT_BROWSER_ARGS")})
        return _FakeProc(stdout, stderr, env, cmd)

    _common_patches(monkeypatch, tmp_path, fake_popen)

    result = bt._run_browser_command("task", "open", ["https://example.com"], timeout=5)

    assert result["success"] is True
    assert result["data"]["title"] == "Example Domain"
    assert len(calls) == 2
    assert calls[0]["args"] is None
    assert calls[1]["args"] == "--no-sandbox,--disable-dev-shm-usage"


def test_does_not_retry_for_non_sandbox_errors(monkeypatch, tmp_path):
    calls = []

    def fake_popen(cmd, stdout=None, stderr=None, stdin=None, env=None, **kwargs):
        calls.append({"cmd": cmd, "args": env.get("AGENT_BROWSER_ARGS")})
        return _FakeProcDnsFailure(stdout, stderr, env, cmd)

    _common_patches(monkeypatch, tmp_path, fake_popen)

    result = bt._run_browser_command("task", "open", ["https://does-not-exist.invalid"], timeout=5)

    assert result["success"] is False
    assert "ERR_NAME_NOT_RESOLVED" in result["error"]
    assert len(calls) == 1


def test_preserves_user_supplied_browser_args_without_retry_override(monkeypatch, tmp_path):
    calls = []

    def fake_popen(cmd, stdout=None, stderr=None, stdin=None, env=None, **kwargs):
        calls.append(env.get("AGENT_BROWSER_ARGS"))
        return _FakeProcDnsFailure(stdout, stderr, env, cmd)

    _common_patches(monkeypatch, tmp_path, fake_popen)
    monkeypatch.setenv("AGENT_BROWSER_ARGS", "--no-sandbox")

    result = bt._run_browser_command("task", "open", ["https://does-not-exist.invalid"], timeout=5)

    assert result["success"] is False
    assert len(calls) == 1
    assert calls[0] == "--no-sandbox"
    assert os.environ["AGENT_BROWSER_ARGS"] == "--no-sandbox"
