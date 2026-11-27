"""Konfiguracja lokalnego pipeline'u audytu umów."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class AuditorConfig:
    model_path: Path = Path(r"E:\polski_audytor_neuro_gguf\bielik_neuro_audytor_q4_k_m.gguf")
    server_exe: Path = Path(r"E:\llama.cpp\build\cuda-rtx3090\bin\llama-server.exe")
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
