"""Terry chat window."""
from __future__ import annotations

import json
from pathlib import Path

from PySide6.QtCore import Qt, QThreadPool, Signal
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from config import (
    CHAT_HISTORY_PATH,
    MAX_SAVED_CHAT_MESSAGES,
    RECENT_CHAT_MESSAGES,
    SYSTEM_PROMPT_PATH,
)
from core.llm.ollama_client import OllamaClient
from core.llm.worker import LlmWorker, ModelCheckWorker


class ChatWindow(QWidget):
    terry_spoke = Signal(str)

    def __init__(self, llm_client: OllamaClient) -> None:
        super().__init__()
        self.llm_client = llm_client
        self.thread_pool = QThreadPool.globalInstance()
        self.messages: list[dict[str, str]] = []
        self._busy = False

        self.setWindowTitle("Terry")
        self.resize(430, 620)
        self.setMinimumSize(360, 500)
        self.setWindowFlag(Qt.WindowType.Tool, True)

        self._build_ui()
        self._apply_style()
        self._load_history()
        self._check_model_async()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(12)

        title = QLabel("Terry")
        title.setObjectName("title")
        subtitle = QLabel("내 컴퓨터에서 살아가는 로컬 AI 동반자")
        subtitle.setObjectName("subtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.chat_body = QWidget()
        self.chat_layout = QVBoxLayout(self.chat_body)
        self.chat_layout.setContentsMargins(0, 0, 0, 0)
        self.chat_layout.setSpacing(10)
        self.chat_layout.addStretch(1)
        self.scroll.setWidget(self.chat_body)
        root.addWidget(self.scroll, 1)

        row = QHBoxLayout()
        self.input = QLineEdit()
        self.input.setPlaceholderText("테리에게 말해줘...")
        self.input.returnPressed.connect(self.send_message)
        self.send_button = QPushButton("전송")
        self.send_button.clicked.connect(self.send_message)
        row.addWidget(self.input, 1)
        row.addWidget(self.send_button)
        root.addLayout(row)

        self.status = QLabel("Gemma 4 연결 확인 중...")
        self.status.setObjectName("status")
        root.addWidget(self.status)

    def _apply_style(self) -> None:
        self.setStyleSheet("""
            QWidget { background: #fff9fc; color: #332a31; font-family: 'Malgun Gothic'; font-size: 14px; }
            QLabel#title { font-size: 24px; font-weight: 700; color: #ef5f9a; }
            QLabel#subtitle { color: #8b7480; margin-bottom: 6px; }
            QLabel#status { color: #9b8a93; font-size: 12px; }
            QScrollArea { background: transparent; }
            QLineEdit {
                border: 1px solid #efd6e2; border-radius: 14px; padding: 11px 13px; background: white;
            }
            QPushButton {
                border: 0; border-radius: 14px; padding: 11px 16px; background: #ef7baa; color: white; font-weight: 700;
            }
            QPushButton:disabled { background: #d9c5ce; }
        """)


    def _check_model_async(self) -> None:
        self.status.setText(f"{self.llm_client.model} 확인 중...")
        worker = ModelCheckWorker(self.llm_client)
        worker.signals.finished.connect(self._on_model_ready)
        worker.signals.error.connect(self._on_model_check_error)
        self.thread_pool.start(worker)

    def _on_model_ready(self, status_text: str) -> None:
        self.status.setText(status_text)

    def _on_model_check_error(self, error: str) -> None:
        self.status.setText("Gemma 4 설치 또는 Ollama 실행 확인 필요")
        self._append_bubble("assistant", f"로컬 AI 준비를 확인해줘. {error}")

    def _system_prompt(self) -> str:
        try:
            return SYSTEM_PROMPT_PATH.read_text(encoding="utf-8").strip()
        except OSError:
            return "너의 이름은 테리다. 사용자의 바탕화면에서 살아가는 친근한 AI 동반자다."

    def _load_history(self) -> None:
        try:
            raw = json.loads(CHAT_HISTORY_PATH.read_text(encoding="utf-8"))
            if isinstance(raw, list):
                self.messages = [m for m in raw if isinstance(m, dict) and m.get("role") in {"user", "assistant"}]
        except (OSError, ValueError):
            self.messages = []

        if not self.messages:
            self.add_message("assistant", "안녕, 고요. 나는 테리야. 아직 기억은 짧지만, 여기서부터 같이 쌓아가자.", persist=False)
        else:
            for message in self.messages[-30:]:
                self._append_bubble(message.get("role", "assistant"), str(message.get("content", "")))

    def _save_history(self) -> None:
        CHAT_HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
        CHAT_HISTORY_PATH.write_text(
            json.dumps(self.messages[-MAX_SAVED_CHAT_MESSAGES:], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _append_bubble(self, role: str, text: str) -> None:
        bubble = QLabel(text)
        bubble.setWordWrap(True)
        bubble.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        bubble.setMaximumWidth(330)
        bubble.setContentsMargins(13, 10, 13, 10)
        if role == "user":
            bubble.setStyleSheet("background:#f0dbe5; border-radius:14px; margin-left:55px;")
            bubble.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        else:
            bubble.setStyleSheet("background:white; border:1px solid #f1dce6; border-radius:14px; margin-right:40px;")
        self.chat_layout.insertWidget(self.chat_layout.count() - 1, bubble)
        self._scroll_to_bottom()

    def _scroll_to_bottom(self) -> None:
        bar = self.scroll.verticalScrollBar()
        bar.setValue(bar.maximum())

    def add_message(self, role: str, text: str, persist: bool = True) -> None:
        self._append_bubble(role, text)
        if persist:
            self.messages.append({"role": role, "content": text})
            self._save_history()

    def send_message(self) -> None:
        if self._busy:
            return
        text = self.input.text().strip()
        if not text:
            return

        self.input.clear()
        self.add_message("user", text)
        self._set_busy(True, "테리가 생각 중...")

        llm_messages = [{"role": "system", "content": self._system_prompt()}] + self.messages[-RECENT_CHAT_MESSAGES:]
        worker = LlmWorker(self.llm_client, llm_messages)
        worker.signals.finished.connect(self._on_reply)
        worker.signals.error.connect(self._on_error)
        self.thread_pool.start(worker)

    def _set_busy(self, busy: bool, status_text: str) -> None:
        self._busy = busy
        self.input.setDisabled(busy)
        self.send_button.setDisabled(busy)
        self.status.setText(status_text)

    def _on_reply(self, reply: str) -> None:
        self.add_message("assistant", reply)
        self.terry_spoke.emit(reply)
        self._set_busy(False, f"{self.llm_client.model} 준비")
        self.input.setFocus()

    def _on_error(self, error: str) -> None:
        message = f"지금은 대답할 수 없어. {error}"
        self._append_bubble("assistant", message)
        self.terry_spoke.emit("잠깐, 내 로컬 AI 연결을 확인해줘.")
        self._set_busy(False, "연결 확인 필요")

    def closeEvent(self, event: QCloseEvent) -> None:
        event.ignore()
        self.hide()
