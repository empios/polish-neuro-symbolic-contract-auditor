"""Zarządzany klient lokalnego llama-server.exe korzystający wyłącznie z `/completion`."""

from __future__ import annotations

import json
import shutil
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from audytor.config import AuditorConfig


def format_chatml(system_prompt: str, user_prompt: str) -> str:
    """Formatuje prompt ChatML dla Bielik-4.5B-v3.0-Instruct."""
    return (
        f"<|im_start|>system\n{system_prompt}<|im_end|>\n"
        f"<|im_start|>user\n{user_prompt}<|im_end|>\n"
        f"<|im_start|>assistant\n"
    )


class LlamaServerClient:
    """Uruchamia i nadzoruje lokalny proces llama-server.exe lub łączy się z działającym endpointem."""

    def __init__(
        self,
        config: AuditorConfig | None = None,
        external_endpoint: str | None = None,
        log_path: Path | None = None,
    ) -> None:
        self.config = config or AuditorConfig()
        self.external_endpoint = external_endpoint.rstrip("/") if external_endpoint else None
        self.log_path = log_path
        self._proc: subprocess.Popen[bytes] | None = None
        self._log_file: Any = None

    @property
    def endpoint(self) -> str:
        return self.external_endpoint or self.config.endpoint

    def start(self) -> None:
        if self.external_endpoint:
            self._wait_for_health(timeout_s=15.0)
            return

        resolved_server = self.config.server_exe
        if not resolved_server.exists():
            which_server = shutil.which(str(resolved_server))
            if which_server:
                resolved_server = Path(which_server)
            else:
                raise FileNotFoundError(
                    f"Nie znaleziono llama-server: {self.config.server_exe}. "
                    "Podaj --server-exe lub ustaw zmienną środowiskową AUDYTOR_SERVER_EXE."
                )
        if not self.config.model_path.exists():
            raise FileNotFoundError(
                f"Nie znaleziono modelu GGUF: {self.config.model_path}. "
                "Pobierz go poleceniem `hf download empios/bielik-4.5b-neuro-audytor-q4_k_m "
                "bielik_neuro_audytor_q4_k_m.gguf --local-dir ./models` "
                "lub podaj --model / zmienną AUDYTOR_MODEL_PATH."
            )

        cmd = [
            str(resolved_server),
            "-m", str(self.config.model_path),
            "--host", self.config.host,
            "--port", str(self.config.port),
            "-ngl", str(self.config.n_gpu_layers),
            "-c", str(self.config.ctx_size),
            "-np", str(self.config.n_parallel),
        ]

        if self.log_path:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            self._log_file = open(self.log_path, "wb")
            stdout_target = self._log_file
        else:
            stdout_target = subprocess.DEVNULL

        self._proc = subprocess.Popen(cmd, stdout=stdout_target, stderr=subprocess.STDOUT)
        try:
            self._wait_for_health(timeout_s=self.config.server_startup_timeout_s)
        except Exception:
            self.stop()
            raise

    def stop(self) -> None:
        if self._proc is not None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self._proc.kill()
            self._proc = None
        if self._log_file is not None:
            self._log_file.close()
            self._log_file = None

    def __enter__(self) -> LlamaServerClient:
        self.start()
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.stop()

    def _wait_for_health(self, timeout_s: float) -> None:
        t0 = time.time()
        while time.time() - t0 < timeout_s:
            if self._proc is not None and self._proc.poll() is not None:
                raise RuntimeError(f"llama-server.exe zakończył się przedwcześnie (kod {self._proc.returncode}).")
            try:
                with urllib.request.urlopen(f"{self.endpoint}/health", timeout=3) as resp:
                    if resp.status == 200:
                        data = json.loads(resp.read().decode("utf-8"))
                        if data.get("status") == "ok":
                            return
            except Exception:
                pass
            time.sleep(0.5)
        raise RuntimeError(f"llama-server nie odpowiedział na /health w ciągu {timeout_s}s.")

    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any],
        n_predict: int | None = None,
        temperature: float | None = None,
    ) -> tuple[dict[str, Any], float]:
        """Wywołuje `/completion` z płaskim `json_schema` (z automatycznym retry na obcięty JSON)."""
        base_predict = n_predict or self.config.max_predict_audit
        attempts = [
            (base_predict, self.config.repeat_penalty),
            (base_predict + 450, max(self.config.repeat_penalty, 1.15)),
        ]
        last_exc: Exception | None = None
        total_ms = 0.0

        for pred, rpen in attempts:
            payload = {
                "prompt": format_chatml(system_prompt, user_prompt),
                "temperature": self.config.temperature if temperature is None else temperature,
                "repeat_penalty": rpen,
                "n_predict": pred,
                "json_schema": json_schema,
                "stop": ["<|im_end|>"],
            }
            req = urllib.request.Request(
                f"{self.endpoint}/completion",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            t0 = time.perf_counter()
            with urllib.request.urlopen(req, timeout=self.config.request_timeout_s) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            total_ms += (time.perf_counter() - t0) * 1000.0
            raw_content = body.get("content", "")
            try:
                parsed = json.loads(raw_content)
                return parsed, total_ms
            except json.JSONDecodeError as exc:
                last_exc = exc
                continue

        raise last_exc or RuntimeError("Nie udało się sparsować odpowiedzi JSON z llama-server.")
