#!/usr/bin/env python3
"""Godot AI Game Builder — entry point.

Launch the desktop chat interface.  If Qt cannot create a window (e.g. no
display server on a headless machine) the error message will tell the user
to set ``QT_QPA_PLATFORM=offscreen`` for headless testing.
"""

import sys

from PySide6.QtWidgets import QApplication

from godotai.ui.chat_window import ChatWindow


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("Godot AI Game Builder")
    app.setOrganizationName("GodotAI")
    window = ChatWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
