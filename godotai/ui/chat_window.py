"""Main chat window matching the Gemini "Ready when you are" UI.

Layout (top → bottom):
  1. A centred "Ready when you are" welcome label that hides once the first
     message is sent.
  2. A scrollable chat area showing user messages, AI responses, and build
     progress logs.
  3. A rounded input bar at the bottom with a text field, a model dropdown,
     and a send button.
"""

from __future__ import annotations

import os
import sys
from functools import partial
from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt, QThread, Signal, QSize
from PySide6.QtGui import QIcon, QAction
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QComboBox, QScrollArea, QFrame,
    QDialog, QFormLayout, QSizePolicy, QApplication, QCheckBox,
    QMenuBar, QFileDialog, QSpacerItem,
)

from ..config import Settings, AVAILABLE_MODELS
from ..core.agent import Agent
from .theme import DARK_STYLESHEET


# ======================================================================
# Worker thread — runs the agent pipeline off the UI thread
# ======================================================================

class BuildWorker(QThread):
    progress = Signal(str)
    finished = Signal(object)  # BuildContext

    def __init__(self, agent: Agent, request: str) -> None:
        super().__init__()
        self.agent = agent
        self.request = request

    def run(self) -> None:
        ctx = self.agent.build_game(
            self.request, progress=lambda msg: self.progress.emit(msg)
        )
        self.finished.emit(ctx)


# ======================================================================
# Settings dialog
# ======================================================================

class SettingsDialog(QDialog):
    def __init__(self, settings: Settings, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.settings = settings
        self.setWindowTitle("Settings")
        self.setMinimumWidth(420)
        layout = QFormLayout(self)

        self.key_input = QLineEdit(settings.api_key)
        self.key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.key_input.setPlaceholderText("Paste your Gemini API key")
        layout.addRow("API Key", self.key_input)

        self.output_input = QLineEdit(settings.output_dir)
        layout.addRow("Output Dir", self.output_input)

        self.export_check = QCheckBox("Auto-export to runnable file")
        self.export_check.setChecked(settings.auto_export)
        layout.addRow(self.export_check)

        btn = QPushButton("Save")
        btn.clicked.connect(self._save)
        layout.addRow(btn)

    def _save(self) -> None:
        self.settings.api_key = self.key_input.text().strip()
        self.settings.output_dir = self.output_input.text().strip()
        self.settings.auto_export = self.export_check.isChecked()
        self.settings.save()
        self.accept()


# ======================================================================
# Main window
# ======================================================================

class ChatWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.settings = Settings.load()
        self.agent = Agent(self.settings)
        self._worker: Optional[BuildWorker] = None

        self.setWindowTitle("Godot AI Game Builder")
        self.resize(860, 640)
        self.setMinimumSize(QSize(600, 420))

        # Central widget
        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # --- Menu bar ---
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu("File")
        settings_action = QAction("Settings", self)
        settings_action.triggered.connect(self._open_settings)
        file_menu.addAction(settings_action)

        open_output = QAction("Open output folder", self)
        open_output.triggered.connect(self._open_output)
        file_menu.addAction(open_output)

        # --- Welcome label ---
        self.welcome = QLabel("Ready when you are")
        self.welcome.setObjectName("welcomeLabel")
        self.welcome.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # --- Chat scroll area ---
        self.chat_scroll = QScrollArea()
        self.chat_scroll.setWidgetResizable(True)
        self.chat_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.chat_container = QWidget()
        self.chat_layout = QVBoxLayout(self.chat_container)
        self.chat_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.chat_layout.setSpacing(8)
        self.chat_layout.setContentsMargins(60, 20, 60, 20)
        self.chat_scroll.setWidget(self.chat_container)

        # Stack: welcome on top, scroll below (welcome hides on first msg)
        root.addWidget(self.welcome, stretch=1)
        root.addWidget(self.chat_scroll, stretch=1)
        self.chat_scroll.setVisible(False)

        # --- Input bar ---
        bar_wrapper = QHBoxLayout()
        bar_wrapper.setContentsMargins(60, 10, 60, 18)

        bar = QFrame()
        bar.setObjectName("inputBar")
        bar_layout = QHBoxLayout(bar)
        bar_layout.setContentsMargins(8, 0, 8, 0)
        bar_layout.setSpacing(6)

        # "+" placeholder icon (static)
        plus = QLabel("+")
        plus.setStyleSheet("color:#6b7394; font-size:20px; background:transparent;")
        bar_layout.addWidget(plus)

        self.chat_input = QLineEdit()
        self.chat_input.setObjectName("chatInput")
        self.chat_input.setPlaceholderText("Describe the game you want to build...")
        self.chat_input.returnPressed.connect(self._send)
        bar_layout.addWidget(self.chat_input, stretch=1)

        self.model_combo = QComboBox()
        self.model_combo.setObjectName("modelCombo")
        for m in AVAILABLE_MODELS:
            short = m.replace("gemini-", "").replace("-", " ").title()
            self.model_combo.addItem(short, m)
        idx = AVAILABLE_MODELS.index(self.settings.model) if self.settings.model in AVAILABLE_MODELS else 0
        self.model_combo.setCurrentIndex(idx)
        self.model_combo.currentIndexChanged.connect(self._model_changed)
        bar_layout.addWidget(self.model_combo)

        self.send_btn = QPushButton("➤")
        self.send_btn.setObjectName("sendBtn")
        self.send_btn.setFixedSize(36, 36)
        self.send_btn.clicked.connect(self._send)
        bar_layout.addWidget(self.send_btn)

        bar_wrapper.addWidget(bar)
        root.addLayout(bar_wrapper)

        self.setStyleSheet(DARK_STYLESHEET)

    # ── helpers ──────────────────────────────────────────────────────
    def _add_bubble(self, text: str, role: str = "ai") -> QLabel:
        lbl = QLabel(text)
        lbl.setWordWrap(True)
        lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        if role == "user":
            lbl.setObjectName("userBubble")
            lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        elif role == "log":
            lbl.setObjectName("logBubble")
        else:
            lbl.setObjectName("aiBubble")
        self.chat_layout.addWidget(lbl)
        # Auto-scroll
        QApplication.processEvents()
        sb = self.chat_scroll.verticalScrollBar()
        sb.setValue(sb.maximum())
        return lbl

    # ── slots ────────────────────────────────────────────────────────
    def _send(self) -> None:
        text = self.chat_input.text().strip()
        if not text or self._worker is not None:
            return

        # First message → switch from welcome to chat
        if self.welcome.isVisible():
            self.welcome.setVisible(False)
            self.chat_scroll.setVisible(True)

        self._add_bubble(text, "user")
        self.chat_input.clear()
        self.chat_input.setPlaceholderText("Building your game...")
        self.chat_input.setEnabled(False)
        self.send_btn.setEnabled(False)

        # Refresh agent settings (user may have changed key/model)
        self.settings = Settings.load()
        self.settings.model = self.model_combo.currentData() or self.settings.model
        self.agent.refresh_gemini(self.settings)

        self._worker = BuildWorker(self.agent, text)
        self._worker.progress.connect(self._on_progress)
        self._worker.finished.connect(self._on_finished)
        self._worker.start()

    def _on_progress(self, msg: str) -> None:
        self._add_bubble(msg, "log")

    def _on_finished(self, ctx: object) -> None:
        from ..skills.base import BuildContext
        assert isinstance(ctx, BuildContext)

        self._worker = None
        self.chat_input.setEnabled(True)
        self.send_btn.setEnabled(True)
        self.chat_input.setPlaceholderText("Describe the game you want to build...")

        pkg = ctx.artifacts.get("package")
        if pkg:
            self._add_bubble(
                f"Your game is ready!\n\n"
                f"📁 Package: {pkg}\n"
                f"🎮 Title: {ctx.spec.get('title', 'Game')}\n"
                f"💰 Coins: {len(ctx.spec.get('coins', []))}\n"
                f"👾 Enemies: {len(ctx.spec.get('enemies', []))}\n\n"
                f"Open the ZIP and run the launcher to play!",
                "ai",
            )
        else:
            self._add_bubble(
                "Build completed but packaging could not finish. "
                f"Check the project at:\n{ctx.project_dir}",
                "ai",
            )

    def _model_changed(self, idx: int) -> None:
        model = self.model_combo.currentData()
        if model:
            self.settings.model = model
            self.settings.save()

    def _open_settings(self) -> None:
        dlg = SettingsDialog(self.settings, self)
        if dlg.exec():
            self.settings = Settings.load()
            self.agent.refresh_gemini(self.settings)

    def _open_output(self) -> None:
        import subprocess, sys
        d = self.settings.output_dir
        if sys.platform == "win32":
            os.startfile(d)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", d])
        else:
            subprocess.Popen(["xdg-open", d])
