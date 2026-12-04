"""Interactive command-line interface"""

import argparse
from pathlib import Path

from voxis.config.load_config import load_command_config
from voxis.core.action_engine import ActionEngine
from voxis.core.registry import Registry
from voxis.core.voice_input import listen, load_voice_config
import pyttsx3

tts = pyttsx3.init()

def speak(text: str) -> None:
    """Speak text and wait for playback to finish before continuing."""
    tts.say(text)
    tts.runAndWait()


def run(
    commands_config_path: str | Path,
    voice_config_path: str | Path
) -> None:
    """Run the interactive CLI using the supplied JSON configuration."""
    config = load_command_config(commands_config_path)
    voice_config = load_voice_config(voice_config_path)
    registry = Registry(config)
    engine = ActionEngine(registry)
    voice_input = listen(voice_config) if voice_config.on == "True" else None
    ready_message = (
        "Ready. Say Hey Voxis, then a command."
        if voice_config.on == "True"
        else "Ready. Type 'exit' or 'quit' to leave."
    )
    print(f"Voxis: {ready_message}")
    speak(ready_message)
    while True:
        try:
            if voice_input is None:
                user_input = input("You: ")
            else:
                user_input = next(voice_input)
                print(f"You: {user_input}")
        except (EOFError, KeyboardInterrupt):
            print("\nVoxis: Goodbye.")
            speak("Goodbye.")
            break
        if user_input.strip().lower() in {"exit", "quit"}:
            print("Voxis: Goodbye.")
            speak("Goodbye")
            break
        command = registry.resolve(user_input)
        if command is None:
            print("Voxis: I don't recognize that command.")
            continue
        result = engine.execute(command)
        if result.success:
            if command.response:
                print(f"Voxis: {command.response}")
                speak(f"{command.response}")
            else:
                print("Voxis: Done.")
        else:
            action_number = (
                result.failed_action_index + 1
                if result.failed_action_index is not None
                else "unknown"
            )
            print(
                f"Voxis: Action {action_number} failed: "
                f"{result.message or 'unknown error'}"
            )


def main() -> None:
    """Parse CLI arguments and start Voxis."""
    parser = argparse.ArgumentParser(description="Voxis text command engine")
    parser.add_argument(
        "--commands_config",
        default="config/commands.json",
        help="Path to the JSON command configuration.",
    )
    parser.add_argument(
        "--voice_config",
        default="config/voice.json",
        help="Path to the JSON voice configuration.",
    )
    args = parser.parse_args()
    try:
        run(args.commands_config, args.voice_config)
    except Exception as exc:
        parser.exit(1, f"Voxis: Could not start: {exc}\n")


if __name__ == "__main__":
    main()
