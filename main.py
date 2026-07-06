"""Terry 0.2 application entry point."""
from __future__ import annotations

import sys

from PySide6.QtGui import QAction, QFont, QFontDatabase, QIcon
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from config import (
    APP_ICON_PATH,
    FONT_DIR,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OLLAMA_TIMEOUT_SEC,
    OLLAMA_KEEP_ALIVE,
    OLLAMA_OPTIONS,
)
from core.llm.ollama_client import OllamaClient
from state import CompanionState
from ui.chat_window import ChatWindow
from ui.desktop_character import DesktopCharacter


def main() -> int:
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName("Terry")
    app.setFont(QFont("Malgun Gothic", 10))

    if FONT_DIR.exists():
        for font_path in FONT_DIR.glob("*.ttf"):
            QFontDatabase.addApplicationFont(str(font_path))

    icon = QIcon(str(APP_ICON_PATH)) if APP_ICON_PATH.exists() else QIcon()
    if not icon.isNull():
        app.setWindowIcon(icon)

    state = CompanionState()
    llm_client = OllamaClient(
        model=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL,
        timeout_sec=OLLAMA_TIMEOUT_SEC,
        keep_alive=OLLAMA_KEEP_ALIVE,
        options=OLLAMA_OPTIONS,
    )

    character = DesktopCharacter(state, app_icon=icon)
    chat = ChatWindow(llm_client)

    def open_chat() -> None:
        chat.show()
        chat.raise_()
        chat.activateWindow()

    character.request_chat_open.connect(open_chat)
    chat.terry_spoke.connect(lambda text: character.show_bubble(text[:42], bubble_sec=4.0))

    tray = QSystemTrayIcon(icon, app)
    tray.setToolTip("Terry - 로컬 AI 데스크톱 동반자")
    menu = QMenu()

    open_action = QAction("대화 열기", menu)
    open_action.triggered.connect(open_chat)
    menu.addAction(open_action)

    show_action = QAction("테리 보이기", menu)
    show_action.triggered.connect(character.show)
    menu.addAction(show_action)

    hide_action = QAction("테리 숨기기", menu)
    hide_action.triggered.connect(character.hide)
    menu.addAction(hide_action)

    menu.addSeparator()
    quit_action = QAction("종료", menu)
    quit_action.triggered.connect(app.quit)
    menu.addAction(quit_action)

    tray.setContextMenu(menu)
    tray.activated.connect(
        lambda reason: open_chat()
        if reason == QSystemTrayIcon.ActivationReason.Trigger
        else None
    )
    tray.show()

    character.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
