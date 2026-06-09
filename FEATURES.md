# Feature List — Godot AI Game Builder

> **100+ features** organised across 6 layers, from the desktop UI down to the
> packaged game.

---

## Layer 1 — Desktop UI (24 features)

1. Dark gradient background matching Gemini design language
2. Centred "Ready when you are" welcome splash
3. Rounded chat input bar with placeholder text
4. Model selector dropdown (5 Gemini models)
5. Send button (click or Enter)
6. Auto-scroll to newest messages
7. User bubbles (right-aligned, dark card)
8. AI response bubbles (left-aligned, transparent)
9. Build-progress log lines (monospace, dim)
10. Settings dialog (API key, output dir, auto-export)
11. API key masked input (password mode)
12. Menu bar (File → Settings, Open output folder)
13. Window resizing with responsive layout
14. Minimum window size enforcement (600×420)
15. Cross-platform native window chrome
16. Custom Qt stylesheet (qlineargradient backgrounds)
17. Selection colour override for chat input
18. ComboBox styled dropdown (dark, rounded)
19. Scrollbar thin-rail styling (6 px, rounded handle)
20. Disabled input state during build
21. Placeholder text change during build ("Building your game…")
22. Thread-safe progress updates via Qt signals
23. Output folder quick-open (xdg-open / startfile)
24. Persistent settings saved to ~/.godot_ai_builder/settings.json

## Layer 2 — Gemini Integration (16 features)

25. Support for 5 model variants (2.5-flash, 2.5-pro, 2.0-flash, 1.5-flash, 1.5-pro)
26. Official `google-genai` SDK (latest, non-deprecated)
27. Streaming text generation support
28. Single-shot generation support
29. JSON-extraction helper (code-fence aware)
30. Structured system instruction injection
31. Temperature control (0.0–2.0)
32. API key via Settings UI
33. API key via GEMINI_API_KEY environment variable
34. API key via GOOGLE_API_KEY environment variable (fallback)
35. Graceful error on missing key (clear message, no crash)
36. Graceful error on network failure
37. Graceful error on malformed JSON response
38. Model hot-swap without restarting the app
39. Arabic + English prompt handling (Gemini is multilingual)
40. Re-initialisation of client when settings change

## Layer 3 — Agent Orchestration (18 features)

41. 20-skill pipeline executed in deterministic order
42. Per-skill try/except isolation (one failure doesn't abort the build)
43. Per-skill progress logging to UI
44. Unique run ID per build (uuid hex)
45. Difficulty selector (easy / normal / hard)
46. Target platform selector (auto / windows / linux / web)
47. Auto-export toggle
48. BuildContext shared state across skills
49. Artifact registry (validation result, build path, package path)
50. Gemini-powered planning with deterministic fallback
51. Agent.refresh_gemini() for live setting changes
52. Background thread execution (never blocks the UI)
53. Progress callback wired through BuildContext
54. Log history preserved per build
55. Output directory per-build isolation (project_{id})
56. Settings re-read before each build
57. Model selection forwarded to Gemini client
58. Temperature forwarded to Gemini client

## Layer 4 — Game Design Skills (16 features)

59. AI-driven game design from natural-language request
60. Structured GameSpec JSON schema (title, platforms, coins, enemies, player…)
61. Fallback handcrafted level when AI is unavailable
62. Platform rect validation (4-element arrays)
63. Auto-scatter coins above platforms
64. Player speed clamping (120–700)
65. Jump velocity clamping (−1100 to −300)
66. Double-jump support
67. Enemy patrol validation (pos, patrol range, speed, colour)
68. Score system (configurable points per coin)
69. HUD instruction text injection
70. Input map generation (move_left, move_right, jump, restart)
71. Physics gravity clamping (600–2400)
72. Camera follow toggle
73. Audio effects toggle
74. Particle effects toggle

## Layer 5 — Godot Project Generation (20 features)

75. Complete project.godot (config_version=5, Godot 4.3)
76. Input action definitions with proper InputEventKey resources
77. Viewport width/height from spec
78. GL Compatibility renderer selected for max portability
79. main.tscn (minimal root scene with script)
80. Game.gd runtime engine — builds entire scene tree from JSON
81. game_config.json (serialised spec, UTF-8, readable)
82. icon.svg (custom generated)
83. export_presets.cfg (Linux + Windows Desktop presets)
84. Platform generation (StaticBody2D + CollisionShape2D + ColorRect)
85. Coin generation (Area2D + CircleShape2D + Polygon2D visual)
86. Enemy generation (CharacterBody2D + patrol AI via metadata)
87. Player generation (CharacterBody2D + jump + horizontal movement)
88. HUD generation (CanvasLayer + score Label + message Label + instructions)
89. Camera2D with position smoothing
90. Particle burst system (tween-driven ColorRect particles)
91. Win condition (all coins collected)
92. Lose conditions (enemy touch, fall off screen)
93. Restart via R key (reload_current_scene)
94. Stomp mechanic (jump on enemy from above kills it)

## Layer 6 — Engine Management & Packaging (14 features)

95. Automatic Godot 4.3-stable download from GitHub releases
96. Linux + Windows archive detection
97. Binary executable permission fix (Linux chmod +x)
98. Cached engine (download once, reuse)
99. System-installed Godot detection (godot4, godot in PATH)
100. Headless import validation (`--import`)
101. Headless export (`--export-release`)
102. Fallback bundle (project + Godot binary + launcher scripts)
103. play.sh launcher for Linux
104. play.bat launcher for Windows
105. ZIP archive creation (shutil.make_archive)
106. Per-game output naming (title-based)
107. Export preset auto-selection by platform
108. 10-minute download timeout for slow connections

---

**Total: 108 features across 6 layers, powered by 20 agent skills.**
