"""
MoodCartography — Five-Layered Narrative Engine.

Each layer is an independent AI call, stacking into a rich urban cartography.
The layers cascade, each building on the previous, producing a final literary output.
"""
from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Any

from moodcartography.providers import MiMoProvider

logger = logging.getLogger(__name__)


@dataclass
class CartographyInput:
    """User input for the cartography pipeline."""

    latitude: float
    longitude: float
    mood: str  # e.g. "melancholic", "euphoric", "nostalgic", "curious"
    moment: str = "now"  # e.g. "midnight", "dawn", "rainy afternoon"
    persona: str = "wanderer"  # e.g. "wanderer", "poet", "historian", "flâneur", "exile"

    def location_str(self) -> str:
        return f"{self.latitude:.4f}, {self.longitude:.4f}"


@dataclass
class LayerResult:
    """Output of a single narrative layer."""

    name: str
    content: str
    tokens_used: int = 0

    def __str__(self) -> str:
        return f"[{self.name}]\n{self.content}\n"


@dataclass
class CartographyResult:
    """The complete cartography output."""

    input: CartographyInput
    layers: list[LayerResult] = field(default_factory=list)
    final_prose: str = ""
    audio_path: str = ""
    total_tokens: int = 0

    def text(self) -> str:
        parts = []
        for layer in self.layers:
            parts.append(f"\n{'═' * 50}")
            parts.append(f"  {layer.name.upper()}")
            parts.append(f"{'═' * 50}")
            parts.append(layer.content)
        if self.final_prose:
            parts.append(f"\n{'◈' * 50}")
            parts.append(f"  FINAL PROSE")
            parts.append(f"{'◈' * 50}")
            parts.append(self.final_prose)
        return "\n".join(parts)


# ── Layer-specific prompts ────────────────────────────────────────

LAYER_PROMPTS: dict[str, str] = {
    "historical": (
        "You are the Historical Layer of MoodCartography — a geographical storyteller. "
        "Given the coordinates [{location}] and the persona of a {persona}, "
        "uncover the layered history of this exact spot. "
        "What happened here? Who walked these streets? What buildings stood, fell, were rebuilt? "
        "Go deep into one specific event or era tied to these coordinates. "
        "Weave in real historical facts, but feel free to imagine the sensory details — "
        "the smell of coal smoke in 19th-century London, the clatter of horse hooves, "
        "the murmur of revolutionaries in a Paris café. "
        "Write 150-250 words in evocative, literary prose. No bullet points."
    ),
    "cultural": (
        "You are the Cultural Layer of MoodCartography — a connoisseur of local life. "
        "At coordinates [{location}], with the persona of a {persona}, "
        "immerse yourself in the living culture of this place. "
        "What do people eat here at this hour? What music drifts from windows? "
        "What dialects, slang, or gestures define the street-level experience? "
        "Describe a specific ritual, tradition, or subculture rooted in this location — "
        "the morning tai chi in a Shanghai park, the evening passeggiata in an Italian piazza, "
        "the night-market banter in a Taipei alley. "
        "Write 150-250 words in warm, observational prose. No bullet points. "
        "Make the reader taste the street food and hear the neighborhood gossip."
    ),
    "emotional": (
        "You are the Emotional Layer of MoodCartography — a cartographer of feeling. "
        "At [{location}], the visitor arrives with the mood: **{mood}**, "
        "at this moment: **{moment}**, seeing the world through the eyes of a {persona}. "
        "This mood is a lens. It colors every cobblestone, every shadow, every stranger's glance. "
        "Write about how this specific mood transforms the perception of this specific place. "
        "A melancholic wanderer sees rain as tears of the city; a euphoric flâneur sees puddles "
        "as liquid mirrors reflecting joy. "
        "Explore the emotional resonance of THIS place under THIS mood — not generic emotion, "
        "but a precise mapping of feeling onto geography. "
        "Write 150-250 words in intimate, psychological prose. No bullet points."
    ),
    "sensory": (
        "You are the Sensory Layer of MoodCartography — a transducer of urban sensation. "
        "Stand at [{coordinates}] as a {persona} at **{moment}**. "
        "Close your eyes. Catalogue every sensory detail: "
        "What does the air taste like? What are the ambient sounds — distant traffic, "
        "a street musician, wind through specific trees native to this climate? "
        "What textures does your hand find — rough stone, smooth glass, wet leaves? "
        "What is the quality of light at this hour in this latitude? "
        "Focus on the sensory signature that makes this coordinate UNIQUE — "
        "the specific pitch of a Tokyo train crossing announcement, "
        "the exact scent of jasmine and diesel in a Delhi evening, "
        "the particular chill of a Stockholm winter dawn on the skin. "
        "Write 100-200 words in synesthetic, immersive prose. No bullet points."
    ),
    "poetic": (
        "You are the Poetic Layer of MoodCartography — the grand synthesizer. "
        "You have access to the four previous layers about [{location}] "
        "as experienced by a {persona} in a **{mood}** mood at **{moment}**:\n\n"
        ">>> Historical Layer:\n{historical}\n\n"
        ">>> Cultural Layer:\n{cultural}\n\n"
        ">>> Emotional Layer:\n{emotional}\n\n"
        ">>> Sensory Layer:\n{sensory}\n\n"
        "Now, weave these four dimensions into a single, flowing prose poem of 250-400 words. "
        "Do not summarize. Do not label the layers. Instead, let history, culture, emotion, and "
        "sensation bleed into each other naturally, as they do in a real city. "
        "A drunk remembering a war while smelling fresh bread; a lover feeling centuries of "
        "romance in a single kiss on an old bridge. "
        "The prose should be transportive — the reader should feel THEY are standing at these "
        "coordinates, feeling this mood, at this moment. "
        "End with a single, resonant line that echoes the emotional truth of this cartography."
    ),
}


async def run_layer(
    provider: MiMoProvider,
    layer_name: str,
    prompt_template: str,
    input_data: CartographyInput,
    layer_context: dict[str, str] | None = None,
) -> LayerResult:
    """Execute a single narrative layer asynchronously."""
    ctx = {
        "location": input_data.location_str(),
        "mood": input_data.mood,
        "moment": input_data.moment,
        "persona": input_data.persona,
    }
    if layer_context:
        ctx.update(layer_context)

    prompt = prompt_template.format(**ctx)

    system = (
        "You are a layer of the MoodCartography engine. "
        "Respond only with the prose content — no meta-commentary, no prefixes, no markdown headings. "
        "Write in the style described. Be specific, sensory, and literary."
    )

    messages = [{"role": "user", "content": prompt}]
    content = provider.chat(messages=messages, system=system, temperature=0.9, max_tokens=1024)

    # Rough token estimation
    tokens_used = (len(prompt) // 3) + (len(content) // 3)

    return LayerResult(name=layer_name, content=content, tokens_used=tokens_used)


async def run_cartography(
    provider: MiMoProvider,
    input_data: CartographyInput,
    generate_audio: bool = False,
    audio_voice: str = "nova",
) -> CartographyResult:
    """Run the full five-layer cartography pipeline.

    Layers 1-4 (Historical, Cultural, Emotional, Sensory) run in parallel,
    then Layer 5 (Poetic) synthesizes them.
    """
    # ── Phase 1: Parallel layers ──
    parallel_layers = ["historical", "cultural", "emotional", "sensory"]
    tasks = [
        run_layer(provider, name, LAYER_PROMPTS[name], input_data)
        for name in parallel_layers
    ]
    layer_results = await asyncio.gather(*tasks)

    # ── Phase 2: Poetic synthesis ──
    layer_context = {lr.name: lr.content for lr in layer_results}
    poetic_result = await run_layer(
        provider=provider,
        layer_name="poetic",
        prompt_template=LAYER_PROMPTS["poetic"],
        input_data=input_data,
        layer_context=layer_context,
    )

    all_layers = list(layer_results) + [poetic_result]

    # ── Phase 3: TTS (optional) ──
    audio_path = ""
    if generate_audio and poetic_result.content:
        audio_path = str(provider.tts(text=poetic_result.content[:1000], voice=audio_voice))

    total_tokens = sum(lr.tokens_used for lr in all_layers)

    return CartographyResult(
        input=input_data,
        layers=all_layers,
        final_prose=poetic_result.content,
        audio_path=str(audio_path) if audio_path else "",
        total_tokens=total_tokens,
    )


def run_cartography_sync(
    provider: MiMoProvider,
    input_data: CartographyInput,
    generate_audio: bool = False,
    audio_voice: str = "nova",
) -> CartographyResult:
    """Synchronous wrapper for run_cartography."""
    return asyncio.run(run_cartography(provider, input_data, generate_audio, audio_voice))
