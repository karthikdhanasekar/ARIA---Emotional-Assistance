# cli.py
# Terminal interface for Aria chatbot with optional voice I/O.
# Run: python cli.py
# Run with voice: python cli.py --voice

import sys
import os
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from chatbot import ChatBot
from chatbot.brain.emotion_tracker import compute_scores, format_terminal_dashboard
from chatbot.brain.voice import speak, listen, stop_speaking, TTS_AVAILABLE, STT_AVAILABLE


BANNER = """
+----------------------------------------------------------+
|              ARIA  -  AI Chat Assistant                  |
|           Powered by Groq  ·  Llama 3.3 70B             |
+----------------------------------------------------------+
|  commands:                                               |
|   mic / voice  - speak instead of typing                 |
|   mute         - toggle Aria's voice on/off              |
|   dashboard    - show emotional analysis dashboard       |
|   history      - show conversation log                   |
|   clear        - wipe the conversation                   |
|   help         - see what Aria can do                    |
|   quit         - exit                                    |
+----------------------------------------------------------+
"""


def format_history(history: list) -> str:
    if not history:
        return "No history yet."
    lines = []
    for i, entry in enumerate(history, 1):
        emotion_str = f" [{entry['emotion']}]" if entry.get("emotion") else ""
        lines.append(f"[{i}] You  : {entry['user']}")
        lines.append(f"     Aria : {entry['bot'][:120]}")
        lines.append(f"     {entry.get('intent', '-')}{emotion_str}")
        lines.append("")
    return "\n".join(lines)


def run_cli():
    parser = argparse.ArgumentParser(description="Aria AI Chat")
    parser.add_argument("--voice", "-v", action="store_true",
                        help="Start with voice output enabled")
    parser.add_argument("--no-voice", action="store_true",
                        help="Disable voice output")
    args = parser.parse_args()

    print(BANNER)

    # voice state
    voice_on = args.voice or False
    if args.no_voice:
        voice_on = False

    if TTS_AVAILABLE:
        print(f"  🔊 Voice output: {'ON (type mute to toggle)' if voice_on else 'OFF (type mute to enable)'}")
    else:
        print("  [voice output not available — install pyttsx3]")

    if STT_AVAILABLE:
        print("  🎤 Voice input: available (type 'mic' or 'voice' to use)")
    else:
        print("  [voice input not available — install SpeechRecognition + PyAudio]")

    print()

    bot = ChatBot(name="Aria")
    greeting = "Hey. What do you want to talk about?"
    print(f"Aria: {greeting}\n")
    if voice_on:
        speak(greeting, emotion="neutral")

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            farewell = "Alright, bye."
            print(f"\n\nAria: {farewell}")
            if voice_on:
                speak(farewell, emotion="neutral", blocking=True)
            break

        if not user_input:
            continue

        lower = user_input.lower()

        # ── built-in commands ────────────────────────────────────────────────

        if lower in ("quit", "exit", "q"):
            farewell = "Bye. Take care."
            print(f"Aria: {farewell}")
            if voice_on:
                speak(farewell, blocking=True)
            break

        elif lower in ("mic", "voice", "speak"):
            if not STT_AVAILABLE:
                print("  Voice input not available. Install SpeechRecognition + PyAudio.\n")
                continue
            spoken = listen()
            if spoken:
                user_input = spoken
                # fall through to normal response below
            else:
                print()
                continue

        elif lower == "mute":
            voice_on = not voice_on
            status = "ON" if voice_on else "OFF"
            print(f"  Voice output is now {status}\n")
            if not voice_on:
                stop_speaking()
            continue

        elif lower == "history":
            print("\n--- history ---")
            print(format_history(bot.get_history()))
            print("---------------\n")
            continue

        elif lower == "clear":
            stop_speaking()
            msg = bot.clear_history()
            print(f"Aria: {msg}\n")
            if voice_on:
                speak(msg)
            continue

        elif lower == "dashboard":
            data = compute_scores(bot.get_history())
            print(format_terminal_dashboard(data, user_name=bot.user_name))
            continue

        elif lower == "help":
            print("""
Aria can:
  - Chat naturally about anything (powered by Llama 3.3 via Groq)
  - Support you emotionally — just talk to her
  - Do math: "25 * 4" / "sqrt 144" / "15% of 200"
  - Tell you the time and date
  - Search the web for current info
  - Speak to you — type 'mute' to toggle voice
  - Listen to you — type 'mic' to use your microphone
  - Show your emotional dashboard: type 'dashboard'
""")
            continue

        # ── get response ─────────────────────────────────────────────────────
        print("Aria: ", end="", flush=True)
        response = bot.respond(user_input)

        if "\n" in response:
            print()
            print(response)
        else:
            print(response)

        # speak the response
        if voice_on and TTS_AVAILABLE:
            history = bot.get_history()
            emotion = history[-1].get("emotion") if history else None
            speak(response, emotion=emotion)

        # mini mood bar after emotional messages
        history = bot.get_history()
        if history:
            last = history[-1]
            if last.get("emotion") and last["emotion"] not in ("happiness", "pride", "venting"):
                data = compute_scores(history)
                scores = data["scores"]
                top = sorted(
                    [(k, v) for k, v in scores.items() if k != "neutral" and v > 5],
                    key=lambda x: x[1], reverse=True
                )[:3]
                if top:
                    bar = "  ".join(f"{k}: {v:.0f}%" for k, v in top)
                    print(f"  [mood: {bar}]")

        print()


if __name__ == "__main__":
    run_cli()
