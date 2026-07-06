"""Ollama client used by Terry."""
from __future__ import annotations

from typing import Any

import requests


class OllamaError(RuntimeError):
    """Friendly error raised at the local-LLM boundary."""


class OllamaClient:
    def __init__(
        self,
        model: str,
        base_url: str,
        timeout_sec: int = 600,
        *,
        keep_alive: str = "10m",
        options: dict[str, Any] | None = None,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout_sec = timeout_sec
        self.keep_alive = keep_alive
        self.options = options or {}

    def list_models(self) -> list[str]:
        """Return model names installed in the local Ollama instance."""
        try:
            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=min(self.timeout_sec, 10),
            )
        except requests.RequestException as exc:
            raise OllamaError(
                "Ollama에 연결할 수 없어. Ollama를 설치하고 실행한 뒤 다시 확인해줘."
            ) from exc

        if response.status_code >= 400:
            raise OllamaError(f"Ollama 상태 확인 실패 ({response.status_code}).")

        try:
            data = response.json()
            models = data.get("models", [])
            return [str(item.get("name", "")) for item in models if item.get("name")]
        except (ValueError, TypeError) as exc:
            raise OllamaError("설치된 Ollama 모델 목록을 읽지 못했어.") from exc

    def model_installed(self) -> bool:
        installed = self.list_models()
        wanted = self.model.strip()
        wanted_base = wanted.split(":", 1)[0]
        for name in installed:
            if name == wanted:
                return True
            if ":" not in wanted and name.split(":", 1)[0] == wanted_base:
                return True
        return False

    def check_ready(self) -> str:
        """Return a human-readable ready state or raise a friendly error."""
        if not self.model_installed():
            raise OllamaError(
                f"모델 '{self.model}'이 아직 설치되지 않았어. "
                f"터미널에서 `ollama pull {self.model}`을 실행해줘."
            )
        return f"{self.model} 준비 완료"

    def chat(self, messages: list[dict[str, str]]) -> str:
        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": False,
                    "keep_alive": self.keep_alive,
                    "options": self.options,
                },
                timeout=self.timeout_sec,
            )
        except requests.Timeout as exc:
            raise OllamaError(
                "Gemma 4 응답 시간이 너무 길어졌어. 모델이 처음 로딩 중이었다면 한 번 더 시도해줘."
            ) from exc
        except requests.RequestException as exc:
            raise OllamaError(
                "Ollama에 연결할 수 없어. Ollama가 실행 중인지 확인해줘."
            ) from exc

        if response.status_code >= 400:
            try:
                detail: Any = response.json()
            except ValueError:
                detail = response.text

            detail_text = str(detail)
            if response.status_code == 404 or "not found" in detail_text.lower():
                raise OllamaError(
                    f"모델 '{self.model}'을 찾지 못했어. `ollama pull {self.model}`을 먼저 실행해줘."
                )
            raise OllamaError(f"Ollama 오류 {response.status_code}: {detail_text}")

        try:
            data = response.json()
            content = data["message"]["content"]
        except (ValueError, KeyError, TypeError) as exc:
            raise OllamaError("Ollama 응답 형식을 읽지 못했어.") from exc

        return str(content).strip()
