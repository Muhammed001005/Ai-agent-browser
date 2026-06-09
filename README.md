# Godot AI Game Builder

A Windows/Linux desktop application that lets you **chat with Google Gemini** and have an autonomous AI agent **design, generate, and export complete Godot 4 games** as ready-to-play files — all without touching the engine yourself.

![screenshot](docs/screenshot.png)

---

## Quick Start

### Run from source (Windows / Linux / macOS)
```bash
# 1. Clone & enter
git clone https://github.com/Muhammed001005/godot-ai-builder.git
cd godot-ai-builder

# 2. Create venv & install deps
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/mac: source .venv/bin/activate
pip install -r requirements.txt

# 3. Run
python main.py
```

### Build a single .exe (Windows)
```
build_windows.bat
```
The executable lands in `dist/GodotAIBuilder.exe`.

---

## How it Works

1. **Open the app** — you see a dark, Gemini-style chat UI.
2. **Paste your API key** in *File → Settings* (get one free at [aistudio.google.com](https://aistudio.google.com/app/apikey)).
3. **Type a game request** in the chat box, e.g.:
   > "Build me a 2D platformer with a blue knight that collects gems and avoids slimes"
4. The **20-skill AI agent** plans the game with Gemini, generates a full Godot 4 project, downloads the engine automatically, and exports a **playable ZIP**.
5. Open the ZIP and run the launcher — your game is ready!

---

## Agent Skills (20)

| # | Skill | Category | Description |
|---|-------|----------|-------------|
| 1 | `plan_game` | design | Turn user request into structured game spec via Gemini |
| 2 | `design_level` | design | Guarantee a valid, reachable platform layout |
| 3 | `player_controller` | gameplay | Configure player movement |
| 4 | `jump_mechanic` | gameplay | Tune jump height, double jump |
| 5 | `enemy_ai` | gameplay | Place & configure patrolling enemies |
| 6 | `collectibles` | gameplay | Generate & place collectible coins |
| 7 | `score_system` | systems | Score tracking (points per coin) |
| 8 | `hud` | systems | Heads-up display (score, instructions) |
| 9 | `input_map` | systems | Keyboard/gamepad input actions |
| 10 | `physics_tuning` | systems | Gravity & physics tuning |
| 11 | `camera` | systems | Smooth camera follow |
| 12 | `audio` | polish | Procedural sound effects |
| 13 | `particles` | polish | Particle bursts on events |
| 14 | `difficulty_balance` | polish | Scale enemies by difficulty |
| 15 | `theme_style` | polish | Colour palette normalisation |
| 16 | `win_lose` | systems | Win/lose conditions & messages |
| 17 | `asset_generation` | build | Write all Godot project files |
| 18 | `validate_project` | build | Headless import validation |
| 19 | `export_build` | build | Export to standalone executable |
| 20 | `package_deliver` | build | ZIP the deliverable |

---

## Feature Highlights

See **[FEATURES.md](FEATURES.md)** for the full 100+ feature list across all layers.

---

## Requirements

- **Python 3.10+**
- **Google Gemini API key** (free tier works)
- Internet connection (to call Gemini & download Godot on first run)

Godot engine is **automatically downloaded** — you do NOT need to install it yourself.

---

## License

MIT
