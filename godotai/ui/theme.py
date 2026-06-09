"""Dark theme stylesheet inspired by the Gemini "Ready when you are" UI."""

DARK_STYLESHEET = """
/* ── Global ──────────────────────────────────────────────────────── */
QMainWindow, QWidget#central {
    background: qlineargradient(
        x1:0.5, y1:0, x2:0.5, y2:1,
        stop:0 #0b0f1a, stop:0.55 #0c1628, stop:1 #0b0f1a
    );
}
QWidget {
    color: #e0e0e0;
    font-family: "Segoe UI", "Inter", "Roboto", sans-serif;
    font-size: 14px;
}

/* ── Chat area ───────────────────────────────────────────────────── */
QScrollArea, QScrollArea > QWidget, QScrollArea > QWidget > QWidget {
    background: transparent;
    border: none;
}
QScrollBar:vertical {
    width: 6px; background: transparent;
}
QScrollBar::handle:vertical {
    background: #3a4060; border-radius: 3px; min-height: 40px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }

/* ── Message bubbles ─────────────────────────────────────────────── */
QLabel#userBubble {
    background: #1d2236;
    border-radius: 16px;
    padding: 12px 18px;
    color: #e8eaf0;
    font-size: 14px;
}
QLabel#aiBubble {
    background: transparent;
    padding: 12px 18px;
    color: #cfd4e0;
    font-size: 14px;
}
QLabel#logBubble {
    background: transparent;
    padding: 4px 18px;
    color: #6b7394;
    font-size: 12px;
    font-family: "Fira Code", "Consolas", monospace;
}

/* ── Welcome text ────────────────────────────────────────────────── */
QLabel#welcomeLabel {
    color: #9aa4c0;
    font-size: 32px;
    font-weight: 300;
    background: transparent;
}

/* ── Input bar ───────────────────────────────────────────────────── */
QFrame#inputBar {
    background: #1b1f30;
    border: 1px solid #2a2f4a;
    border-radius: 26px;
    min-height: 48px;
    max-height: 48px;
    padding: 0 8px;
}
QLineEdit#chatInput {
    background: transparent;
    border: none;
    color: #d0d4e0;
    font-size: 15px;
    padding-left: 10px;
    selection-background-color: #3a5090;
}
QLineEdit#chatInput::placeholder {
    color: #6b7394;
}

/* ── Buttons & combos ────────────────────────────────────────────── */
QPushButton#sendBtn {
    background: transparent;
    border: none;
    color: #7b8dc0;
    font-size: 18px;
    padding: 4px 10px;
    border-radius: 14px;
}
QPushButton#sendBtn:hover { background: #252a42; }

QComboBox#modelCombo {
    background: #252a42;
    border: 1px solid #3a4060;
    border-radius: 14px;
    padding: 4px 12px;
    color: #a0aac4;
    font-size: 13px;
    min-width: 90px;
}
QComboBox#modelCombo::drop-down { border: none; }
QComboBox#modelCombo QAbstractItemView {
    background: #1b1f30; border: 1px solid #3a4060;
    selection-background-color: #2a3456; color: #d0d4e0;
}

/* ── Settings dialog ─────────────────────────────────────────────── */
QDialog { background: #13172a; }
QLineEdit { background: #1b1f30; border: 1px solid #2a2f4a; border-radius: 8px;
            padding: 8px 12px; color: #e0e0e0; }
QPushButton { background: #2a3456; border: none; border-radius: 8px;
              padding: 8px 20px; color: #c0c8e0; }
QPushButton:hover { background: #3a4570; }

/* ── Menu bar ────────────────────────────────────────────────────── */
QMenuBar { background: transparent; color: #8090b0; font-size: 13px; }
QMenuBar::item:selected { background: #252a42; border-radius: 6px; }
QMenu { background: #1b1f30; border: 1px solid #2a2f4a; }
QMenu::item:selected { background: #2a3456; }
"""
