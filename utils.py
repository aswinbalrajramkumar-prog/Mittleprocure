"""
Shared utilities — Claude API wrapper, file helpers, output formatting
"""

import os
import json
import csv
import re
from datetime import datetime
import anthropic

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
MODEL = "claude-opus-4-5"


def ask_claude(system_prompt: str, user_message: str, max_tokens: int = 1500) -> str:
    """Send a message to Claude and return the text response."""
    message = client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}]
    )
    return message.content[0].text


def ask_claude_json(system_prompt: str, user_message: str, max_tokens: int = 1500) -> dict:
    """Send a message to Claude and parse the response as JSON."""
    full_system = system_prompt + "\n\nRespond ONLY with valid JSON. No explanation, no markdown fences, no preamble."
    raw = ask_claude(full_system, user_message, max_tokens)
    # Strip markdown fences if present
    raw = re.sub(r"^```(?:json)?\s*", "", raw.strip())
    raw = re.sub(r"\s*```$", "", raw.strip())
    return json.loads(raw)


def load_csv(filepath: str) -> list[dict]:
    """Load a CSV file and return list of dicts."""
    rows = []
    with open(filepath, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


def save_output(filename: str, content: str):
    """Save text content to the output folder."""
    os.makedirs("output", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = f"output/{timestamp}_{filename}"
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"\n  ✓ Saved to {path}\n")
    return path


def divider(title: str = ""):
    line = "─" * 60
    if title:
        print(f"\n  {line}")
        print(f"  {title}")
        print(f"  {line}\n")
    else:
        print(f"\n  {line}\n")


def prompt_file(label: str, extension: str = ".csv") -> str:
    """Ask user for a file path and validate it exists."""
    while True:
        path = input(f"\n  {label}: ").strip().strip('"')
        if os.path.exists(path):
            return path
        # Try relative to data/ folder
        data_path = os.path.join("data", path)
        if os.path.exists(data_path):
            return data_path
        print(f"  ✗ File not found: {path}. Try again.")


def confirm(question: str) -> bool:
    answer = input(f"\n  {question} (y/n): ").strip().lower()
    return answer == "y"
