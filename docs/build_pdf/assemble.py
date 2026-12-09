"""Assemble docs/MANUAL.md from the chapter files in docs/manual/.

Chapters are concatenated in file-name order (A* = Part I, B* = Part II), separated by one blank line.
Run from anywhere:  python docs/build_pdf/assemble.py
"""
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1]


def assembled() -> str:
    parts = sorted((DOCS / "manual").glob("[AB][0-9][0-9]-*.md"))
    return "\n\n".join(p.read_text(encoding="utf-8").replace("\r\n", "\n").strip("\n") for p in parts) + "\n"


if __name__ == "__main__":
    (DOCS / "MANUAL.md").write_text(assembled(), encoding="utf-8", newline="\n")
    print("wrote", DOCS / "MANUAL.md")
