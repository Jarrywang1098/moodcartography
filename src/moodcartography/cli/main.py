"""
MoodCartography CLI — the command-line interface to the cartography engine.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import click
from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown

from moodcartography.narratives import CartographyInput, run_cartography_sync
from moodcartography.providers import MiMoProvider

load_dotenv()
console = Console()


@click.group()
@click.version_option(version="0.1.0", prog_name="MoodCartography")
def cli():
    """🌍 MoodCartography — AI-powered urban emotional cartography.

    Fuse coordinates + mood into rich, multi-layered literary cityscapes
    powered by Xiaomi MiMo multimodal models.
    """


@cli.command()
@click.option("--lat", type=float, required=True, help="Latitude (e.g. 48.8566 for Paris)")
@click.option("--lon", type=float, required=True, help="Longitude (e.g. 2.3522 for Paris)")
@click.option(
    "--mood",
    type=str,
    required=True,
    help="Your mood: melancholic, euphoric, nostalgic, curious, restless, serene...",
)
@click.option(
    "--moment",
    type=str,
    default="now",
    help="Time of day: midnight, dawn, rainy afternoon, golden hour... [default: now]",
)
@click.option(
    "--persona",
    type=str,
    default="wanderer",
    help="Your lens: wanderer, poet, historian, flâneur, exile, dreamer... [default: wanderer]",
)
@click.option(
    "--model",
    type=click.Choice(["flash", "pro"]),
    default="flash",
    help="MiMo model tier [default: flash]",
)
@click.option(
    "--audio/--no-audio",
    default=False,
    help="Generate TTS audio of the final prose [default: no-audio]",
)
@click.option(
    "--output",
    type=click.Path(),
    default=None,
    help="Save output to a file (JSON format including all layers)",
)
@click.option(
    "--api-key",
    type=str,
    default=None,
    help="MiMo API key (or set MIMO_API_KEY env variable)",
)
def map(
    lat: float,
    lon: float,
    mood: str,
    moment: str,
    persona: str,
    model: str,
    audio: bool,
    output: str | None,
    api_key: str | None,
):
    """Create an emotional cartography from coordinates and a mood."""

    api_key = api_key or os.getenv("MIMO_API_KEY")
    if not api_key:
        console.print("[red]Error:[/red] MiMo API key required. Set MIMO_API_KEY env var or pass --api-key.")
        raise click.Abort()

    provider = MiMoProvider(api_key=api_key)
    chat_model = "miMo-V2.5-Pro" if model == "pro" else "miMo-V2.5-Flash"
    # Override the default model on the provider
    provider.MODELS["chat"] = chat_model

    console.print(f"[bold cyan]🌍 MoodCartography[/bold cyan]")
    console.print(f"   Location: ({lat:.4f}, {lon:.4f})")
    console.print(f"   Mood: {mood}  |  Moment: {moment}  |  Persona: {persona}")
    console.print(f"   Model: {chat_model}")
    console.print()

    input_data = CartographyInput(
        latitude=lat,
        longitude=lon,
        mood=mood,
        moment=moment,
        persona=persona,
    )

    with console.status("[bold green]Mapping the cityscape...[/bold green]"):
        result = run_cartography_sync(
            provider=provider,
            input_data=input_data,
            generate_audio=audio,
        )

    console.print(Markdown(result.text()))
    console.print(f"\n[dim]Total estimated tokens: {result.total_tokens:,}[/dim]")

    if audio and result.audio_path:
        console.print(f"[green]🎧 Audio saved:[/green] {result.audio_path}")

    if output:
        _save_output(result, output)


@cli.command()
@click.option("--lat", type=float, required=True)
@click.option("--lon", type=float, required=True)
@click.option("--api-key", type=str, default=None)
@click.option("--output-dir", type=click.Path(), default="moodcartography_output")
def explore(
    lat: float,
    lon: float,
    api_key: str | None,
    output_dir: str,
):
    """Explore a location with multiple moods and personas at different moments.

    Generates a set of cartographies for comparison — how does the same place
    change across moods and times?
    """
    api_key = api_key or os.getenv("MIMO_API_KEY")
    if not api_key:
        console.print("[red]Error:[/red] MiMo API key required.")
        raise click.Abort()

    provider = MiMoProvider(api_key=api_key)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    moods = ["melancholic", "euphoric", "nostalgic"]
    moments = ["midnight", "dawn", "golden hour"]

    console.print(f"[bold cyan]🌍 Exploring ({lat:.4f}, {lon:.4f})...[/bold cyan]")

    for mood in moods:
        for moment in moments:
            safe_name = f"{mood}_{moment.replace(' ', '_')}"
            console.print(f"\n  [bold]{mood}[/bold] @ {moment}...", end=" ")

            input_data = CartographyInput(
                latitude=lat, longitude=lon,
                mood=mood, moment=moment,
            )
            result = run_cartography_sync(provider=provider, input_data=input_data)

            out_file = output_path / f"{safe_name}.json"
            _save_output(result, str(out_file))
            console.print(f"[green]✓[/green] ({result.total_tokens:,} tokens)")

    console.print(f"\n[green]✓[/green] All cartographies saved to [bold]{output_dir}/[/bold]")


def _save_output(result, output_path: str):
    """Save cartography result as JSON."""
    data = {
        "input": {
            "latitude": result.input.latitude,
            "longitude": result.input.longitude,
            "mood": result.input.mood,
            "moment": result.input.moment,
            "persona": result.input.persona,
        },
        "layers": [
            {"name": lr.name, "content": lr.content, "tokens_used": lr.tokens_used}
            for lr in result.layers
        ],
        "final_prose": result.final_prose,
        "audio_path": result.audio_path,
        "total_tokens": result.total_tokens,
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    console.print(f"[dim]   📄 Output: {output_path}[/dim]")


if __name__ == "__main__":
    cli()
