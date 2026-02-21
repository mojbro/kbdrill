#!/usr/bin/env python3
"""kbdrill - a keyboard drilling tool for practicing typing code snippets."""

from __future__ import annotations

import argparse
import os
import shlex
import subprocess
import sys
import time
import tempfile
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:
    tomllib = None  # type: ignore[assignment]

MARKER = "---- Type the code above below this line ----"

CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "kbdrill"
CONFIG_FILE = CONFIG_DIR / "config.toml"

COMMENT_BY_EXT = {
    ".go": "//",
    ".js": "//",
    ".ts": "//",
    ".java": "//",
    ".c": "//",
    ".cc": "//",
    ".cpp": "//",
    ".h": "//",
    ".hpp": "//",
    ".rs": "//",
    ".swift": "//",
    ".kt": "//",
    ".cs": "//",
    ".py": "#",
    ".sh": "#",
    ".bash": "#",
    ".zsh": "#",
    ".yaml": "#",
    ".yml": "#",
    ".toml": "#",
    ".rb": "#",
    ".r": "#",
    ".lua": "--",
    ".hs": "--",
    ".sql": "--",
    ".elm": "--",
    ".ex": "#",
    ".exs": "#",
    ".clj": ";;",
    ".lisp": ";;",
    ".el": ";;",
    ".zig": "//",
    ".nim": "#",
    ".txt": "#",
}


def normalize_for_compare(text: str) -> str:
    """Normalize whitespace for fair comparison."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = "\n".join(line.rstrip() for line in text.split("\n"))
    return text.strip("\n")


def comment_block(text: str, prefix: str) -> str:
    lines = text.splitlines()
    return "\n".join(f"{prefix} {line}" if line.strip() else prefix for line in lines) + "\n"


def infer_comment_prefix(template_path: Path) -> str:
    return COMMENT_BY_EXT.get(template_path.suffix.lower(), "//")


def make_exercise_file(template_text: str, comment_prefix: str) -> str:
    commented = comment_block(template_text, comment_prefix)

    header = (
        f"{comment_prefix} EXERCISE: The reference code is commented out below.\n"
        f"{comment_prefix} Type it out exactly in the space below the marker line.\n"
        f"{comment_prefix} Save and close your editor when you're done.\n\n"
    )

    return header + commented + "\n" + f"{comment_prefix} {MARKER}\n"


def extract_user_part(exercise_text: str, comment_prefix: str) -> str:
    marker_line = f"{comment_prefix} {MARKER}"
    if marker_line not in exercise_text:
        raise ValueError("Can't find the marker line — did you accidentally delete it?")

    user_part = exercise_text.split(marker_line, 1)[1]
    if user_part.startswith("\n"):
        user_part = user_part[1:]
    return user_part


def show_colored_diff(expected: str, got: str) -> None:
    with (
        tempfile.NamedTemporaryFile("w", suffix=".expected", delete=False) as f_expected,
        tempfile.NamedTemporaryFile("w", suffix=".got", delete=False) as f_got,
    ):
        f_expected.write(expected + "\n")
        f_got.write(got + "\n")
        f_expected.flush()
        f_got.flush()

        try:
            subprocess.run(
                ["diff", "-u", "--color=always", f_expected.name, f_got.name],
                check=False,
            )
        finally:
            os.unlink(f_expected.name)
            os.unlink(f_got.name)


def load_config() -> dict[str, str]:
    if not CONFIG_FILE.exists():
        return {}
    text = CONFIG_FILE.read_text(encoding="utf-8")
    if tomllib is not None:
        return tomllib.loads(text)
    # Minimal fallback parser for key = "value" lines (Python 3.10)
    cfg: dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            k, _, v = line.partition("=")
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            cfg[k] = v
    return cfg


def save_config(cfg: dict[str, str]) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    lines = [f'{k} = "{v}"' for k, v in sorted(cfg.items())]
    CONFIG_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


def handle_config(argv: list[str]) -> int:
    """Handle `kbdrill config [key] [value]`."""
    cfg = load_config()

    if not argv:
        if not cfg:
            print("No config set yet. Example:")
            print(f"  kbdrill config editor vim")
            print(f"\nConfig file: {CONFIG_FILE}")
            return 0
        print(f"Config ({CONFIG_FILE}):\n")
        for k, v in sorted(cfg.items()):
            print(f"  {k} = {v}")
        return 0

    key = argv[0]
    if len(argv) == 1:
        if key in cfg:
            print(cfg[key])
        else:
            print(f"'{key}' is not set.", file=sys.stderr)
            return 1
        return 0

    value = " ".join(argv[1:])
    cfg[key] = value
    save_config(cfg)
    print(f"Saved: {key} = {value}")
    print(f"  ({CONFIG_FILE})")
    return 0


def resolve_editor(editor_arg: str | None) -> str:
    if editor_arg:
        return editor_arg
    cfg = load_config()
    if editor := cfg.get("editor"):
        return editor
    if env := os.environ.get("EDITOR"):
        return env
    if env := os.environ.get("VISUAL"):
        return env
    return "vi"


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1] == "config":
        return handle_config(sys.argv[2:])

    ap = argparse.ArgumentParser(
        description="kbdrill — practice typing by retyping code snippets.",
        epilog="Run 'kbdrill config editor <name>' to save your preferred editor.",
    )
    ap.add_argument("template", help="Template file to practice, e.g. exercises/easy.go")
    ap.add_argument(
        "-o", "--out", help="Output exercise file (default: drill_<name>.<ext>)",
    )
    ap.add_argument(
        "-c", "--comment",
        help="Comment prefix, e.g. // or # (default: auto-detected from file extension)",
    )
    ap.add_argument(
        "-e", "--editor",
        default=None,
        help="Editor to use (default: saved config, $EDITOR, $VISUAL, or vi)",
    )
    args = ap.parse_args()

    template_path = Path(args.template)
    if not template_path.exists():
        print(f"Template file not found: {template_path}", file=sys.stderr)
        return 2

    comment_prefix = args.comment or infer_comment_prefix(template_path)

    out_path = (
        Path(args.out)
        if args.out
        else Path(f"drill_{template_path.stem}{template_path.suffix}")
    )

    template_text = template_path.read_text(encoding="utf-8")
    exercise_text = make_exercise_file(template_text, comment_prefix)
    out_path.write_text(exercise_text, encoding="utf-8")

    editor = resolve_editor(args.editor)
    editor_cmd = shlex.split(editor)
    print(f"Opening {out_path} in {editor_cmd[0]}...")

    start = time.time()
    try:
        subprocess.run([*editor_cmd, str(out_path)], check=False)
    except FileNotFoundError:
        print(
            f"Editor '{editor_cmd[0]}' not found. "
            "Run 'kbdrill config editor <name>' or set $EDITOR.",
            file=sys.stderr,
        )
        return 2
    elapsed = time.time() - start

    edited = out_path.read_text(encoding="utf-8")
    try:
        user_part = extract_user_part(edited, comment_prefix)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        return 2

    expected = normalize_for_compare(template_text)
    got = normalize_for_compare(user_part)

    if got == expected:
        print(f"\u2705 Perfect! Time: {elapsed:.1f}s  ({template_path.name})")
        return 0

    print(f"\u274c Not quite. Time: {elapsed:.1f}s  ({template_path.name})\n")
    show_colored_diff(expected, got)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
