# 🌍 MoodCartography

> *"Every coordinate is a poem waiting to be read. Every mood is a map."*

**MoodCartography** is an AI-powered urban emotional cartography engine. You give it GPS coordinates and a mood — it returns a rich, five-layered literary cityscape, woven by **Xiaomi MiMo multimodal models**.

---

## ✨ Concept

Cities aren't just geography. They're layers of history, culture, emotion, and sensation compressed into every street corner. MoodCartography peels these layers apart and reweaves them through the lens of your current mood.

```
Input:  (48.8566, 2.3522) + "melancholic" + "midnight" + "poet"
       ↓
       ┌─────────────────────────────────────────────┐
       │  🏛️  Historical Layer  →  Revolutionary     │
       │       ghosts in Saint-Germain cafés          │
       │  🥐  Cultural Layer    →  The last baker's   │
       │       croissant at 3 AM                      │
       │  💙  Emotional Layer   →  Melancholy as a    │
       │       filter on Haussmann's boulevards       │
       │  🌧️  Sensory Layer     →  Wet cobblestones,  │
       │       distant accordion, diesel + perfume    │
       │  ✨  Poetic Layer      →  SYNTHESIS — a      │
       │       prose poem of all four dimensions      │
       └─────────────────────────────────────────────┘
       ↓
Output: A 1000+ word literary cityscape + narrated audio 🌃🎧
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- A [Xiaomi MiMo API](https://platform.xiaomimimo.com) key
- (Optional) A mood

### Installation

```bash
git clone https://github.com/Jarrywang1098/moodcartography.git
cd moodcartography
pip install -e .
```

### First Cartography

```bash
# Set your MiMo API key
export MIMO_API_KEY="sk-your-key-here"

# Map Paris at midnight, feeling melancholic
moodcartography map \
  --lat 48.8566 \
  --lon 2.3522 \
  --mood melancholic \
  --moment midnight \
  --persona poet

# With audio narration:
moodcartography map \
  --lat 35.6762 \
  --lon 139.6503 \
  --mood curious \
  --moment dawn \
  --persona wanderer \
  --audio
```

### Batch Exploration

Generate a matrix of moods × moments for a deep cartographic study:

```bash
moodcartography explore \
  --lat 40.7128 \
  --lon -74.0060 \
  --output-dir "./nyc_cartographies"
```

This produces 3 moods × 3 moments = 9 unique cartographies of New York City.

---

## 🏗️ Architecture

```
src/moodcartography/
├── providers/
│   └── mimo.py          # MiMo API client (Chat + Vision + TTS)
├── narratives/
│   └── layers.py        # Five-layer cartography engine
├── cli/
│   └── main.py          # Click-based CLI interface
└── __init__.py
```

### The Five Layers

| Layer | Model | Purpose | Parallel? |
|-------|-------|---------|-----------|
| 🏛️ **Historical** | miMo-V2.5-Flash | Events, eras, ghosts of the past | ✅ Yes |
| 🎭 **Cultural** | miMo-V2.5-Flash | Food, music, rituals, street life | ✅ Yes |
| 💜 **Emotional** | miMo-V2.5-Flash | Mood × geography resonance | ✅ Yes |
| 👁️ **Sensory** | miMo-V2.5-Flash | Sound, smell, texture, light | ✅ Yes |
| ✨ **Poetic** | miMo-V2.5-Pro | Grand synthesis of all four | ⏳ After |

Layers 1-4 run in parallel (~4 concurrent MiMo API calls), then Layer 5 synthesizes them with full context.

---

## 🤖 MiMo Integration

MoodCartography is built from the ground up around **Xiaomi MiMo's multimodal API**:

| Capability | MiMo Model | Usage in MoodCartography |
|-----------|-----------|--------------------------|
| **Text Generation** | miMo-V2.5-Flash / Pro | All five narrative layers |
| **Vision** | miMo-V2.5-Vision | Future: analyze street-level photos |
| **TTS** | miMo-TTS-1.0 | Narrate the final prose poem |

### Claude Code / Cursor Integration

MoodCartography was developed using **Claude Code** with MiMo API as the backend — demonstrating seamless MiMo integration in professional developer workflows:

```bash
# In Claude Code, configure MiMo as a provider:
export MIMO_API_KEY="sk-..."
claude --model mimo/flash
```

The MiMo provider in this project (`providers/mimo.py`) uses the **OpenAI-compatible API** format, making it plug-and-play with any tool that speaks the OpenAI API protocol — including Cursor, Continue.dev, OpenClaw, and more.

---

## 📖 Examples

### Tokyo, curious wanderer at dawn

```bash
moodcartography map \
  --lat 35.6762 --lon 139.6503 \
  --mood curious \
  --moment dawn \
  --persona wanderer
```

### Venice, amorous exile at twilight

```bash
moodcartography map \
  --lat 45.4408 --lon 12.3155 \
  --mood amorous \
  --moment twilight \
  --persona exile \
  --audio
```

### Marrakech medina, restless historian at noon

```bash
moodcartography map \
  --lat 31.6258 --lon -7.9891 \
  --mood restless \
  --moment noon \
  --persona historian \
  --model pro
```

---

## 🔧 Configuration

See [`examples/config.yaml`](examples/config.yaml) for a full configuration template with presets for moods, moments, personas, and model settings.

Environment variables:
- `MIMO_API_KEY` — Your Xiaomi MiMo API key (required)

---

## 📊 Token Economics

A single cartography session typically consumes **3,000-6,000 tokens** across all five layers. This makes MoodCartography an ideal use case for the [Xiaomi MiMo Orbit 100T Token Plan](https://100t.xiaomimimo.com/) — each generated cityscape is a meaningful, creative AI output that justifies significant computation.

For the **Explore** mode (9 cartographies), expect **27,000-54,000 tokens** per city studied.

---

## 🗺️ Roadmap

- [ ] Street-level photo → MiMo Vision → enrich Sensory layer
- [ ] Real-time weather API → contextualize moment descriptions
- [ ] Web UI with interactive map + audio player
- [ ] User-generated cartography sharing platform
- [ ] Multi-city comparative cartography (Paris vs. Tokyo under the same mood)
- [ ] Historical map overlay — 1900s Paris vs. today
- [ ] MiMo streaming responses for real-time prose generation

---

## 📝 License

MIT — see [LICENSE](LICENSE).

---

## 🙏 Acknowledgments

Built with passion for cities, poetry, and the transformative potential of AI.

Powered by [Xiaomi MiMo](https://mimo.xiaomi.com/) — the multimodal large language model covering text, vision, and speech.

---

> *"The city is a discourse, and this discourse is actually a language: the city speaks to its inhabitants, we speak our city."*
> — Roland Barthes
