"""Konfiguracja lokalnego pipeline'u audytu umów."""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass, field
from pathlib import Path


def _default_model_path() -> Path:
    env_val = os.environ.get("AUDYTOR_MODEL_PATH")
    if env_val:
        return Path(env_val)
    return Path("models") / "bielik_neuro_audytor_q4_k_m.gguf"


def _default_server_exe() -> Path:
    env_val = os.environ.get("AUDYTOR_SERVER_EXE")
    if env_val:
        return Path(env_val)
    for candidate in ("llama-server", "llama-server.exe"):
        found = shutil.which(candidate)
        if found:
            return Path(found)
    return Path("llama-server.exe" if os.name == "nt" else "llama-server")


@dataclass(slots=True)
class AuditorConfig:
    model_path: Path = field(default_factory=_default_model_path)
    server_exe: Path = field(default_factory=_default_server_exe)
    host: str = "127.0.0.1"
    port: int = 8089
    n_gpu_layers: int = 99
    ctx_size: int = 8192
    n_parallel: int = 1
    temperature: float = 0.0
    repeat_penalty: float = 1.08
    request_timeout_s: float = 120.0
    server_startup_timeout_s: float = 90.0
    max_predict_audit: int = 900
    max_predict_router: int = 280
    max_predict_context: int = 360
    verify_redline: bool = True
    max_redline_retries: int = 1

    @property
    def endpoint(self) -> str:
        return f"http://{self.host}:{self.port}"
