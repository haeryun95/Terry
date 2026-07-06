"""Background workers so local-model tasks never freeze the UI."""
from __future__ import annotations

from PySide6.QtCore import QObject, QRunnable, Signal, Slot

from core.llm.ollama_client import OllamaClient


class WorkerSignals(QObject):
    finished = Signal(str)
    error = Signal(str)


class LlmWorker(QRunnable):
    def __init__(self, client: OllamaClient, messages: list[dict[str, str]]) -> None:
        super().__init__()
        self.client = client
        self.messages = messages
        self.signals = WorkerSignals()

    @Slot()
    def run(self) -> None:
        try:
            reply = self.client.chat(self.messages)
        except Exception as exc:  # worker boundary
            self.signals.error.emit(str(exc))
            return
        self.signals.finished.emit(reply)


class ModelCheckWorker(QRunnable):
    def __init__(self, client: OllamaClient) -> None:
        super().__init__()
        self.client = client
        self.signals = WorkerSignals()

    @Slot()
    def run(self) -> None:
        try:
            status = self.client.check_ready()
        except Exception as exc:
            self.signals.error.emit(str(exc))
            return
        self.signals.finished.emit(status)
