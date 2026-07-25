# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**法考 Agent** — a Flask web app that uses LLM (via LangChain) to generate mind maps for Chinese Bar Exam (法考) study materials. Users input a legal topic, and the system runs a 3-stage LLM chain to produce a structured mind map node-edge graph with auto-layout.

## Commands

```bash
# Run the Flask dev server
python main.py
# Opens at http://127.0.0.1:5000

# Activate venv
source venv/Scripts/activate  # git bash
# or: source venv/bin/activate  # linux
```

No build/lint/test commands configured. Dependencies are managed directly via `venv/` (no requirements.txt or pyproject.toml — install with `pip install flask langchain-core langchain-openai pydantic`).

## Architecture

```
main.py                  — Flask entry point, serves static frontend, registers blueprints
├── api/                 — Flask blueprints (HTTP layer)
│   ├── mindmap_api.py   — POST /process, /voice, /click
│   └── setting_config.py— GET/POST /api/settings, GET /api/settings/presets
├── service/             — Business logic
│   └── mindmap/
│       └── mindmap.py   — save_text_input(), generate_from_txt()
├── module/              — AI components
│   └── mindmap/
│       ├── generator.py — MindMapGenerator: 3-stage LLM chain + auto-layout
│       └── schema.py    — Pydantic models: MindMap, MapNode, MapEdge
├── common/              — Shared utilities
│   ├── apikey.py        — APIKeyStore: loads config/apikey.json, creates LangChain LLM
│   ├── template.py      — TemplateLoader: loads prompt templates from data/*.json
│   └── file_utils.py    — save_string() helper
├── config/              — API key config (JSON)
├── data/                — Frontend HTML + prompt template JSON files
│   ├── index.html       — Single-page frontend (text input, voice, settings modal)
│   ├── mindmap_structure.json — Round 1 prompt: topic → hierarchical outline
│   ├── mindmap_review.json    — Round 2 prompt: review & correct the outline
│   ├── mindmap_format.json    — Round 3 prompt: outline → structured JSON
│   └── mindmap_retry.json     — Retry prompt: fix validation errors
├── temp/                — Runtime: user input logs + LLM interaction logs
├── output/              — Generated mind map JSON files
└── build/server/        — PyInstaller standalone executable artifacts
```

### 3-Stage Mind Map Generation Pipeline (MindMapGenerator)

1. **Structure** — LLM receives topic, outputs a hierarchical indented list of nodes
2. **Review** — Same topic + round 1 output sent to LLM for self-correction
3. **Format** — Corrected outline → JSON with nodes (id, x, y, text, color) and edges (id, s, t)
4. **Auto-layout** — BFS for depth, DFS for Y positioning, layer-based X positioning

Validation uses Pydantic (MindMap model) with up to 3 retries via `mindmap_retry.json` template.

### API Key Configuration

`config/apikey.json` stores provider, api_key, base_url, model. Environment variable `{PROVIDER}_API_KEY` can override the key. A DeepSeek preset is built-in (deepseek-v4-flash model).

## Key Design Decisions

- **LangChain ChatOpenAI** used as the LLM interface (OpenAI-compatible API, works with DeepSeek/anything OpenAI-compatible)
- **Frontend** is a single HTML file served by Flask with no build step
- **Color by depth level**: Level 1=#FF6B6B, 2=#4ECDC4, 3=#45B7D1, 4=#96CEB4, 5+=#DDA0DD
- **Coordinate auto-layout**: tree topology with left-to-right rendering, non-overlapping
