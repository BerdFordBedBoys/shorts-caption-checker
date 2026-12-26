#!/usr/bin/env python3
"""Check SRT captions for short-form video readability.

The tool is intentionally dependency-free so creators can run it anywhere
Python 3.9+ is available. It reports overlapping cues, long lines, fast
reading speed, very short cues, and long silent gaps.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

TIME_RE = re.compile(
    r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s+-->\s+"
    r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})"
)


@dataclass(frozen=True)
class Cue:
    index: int
    start: float
    end: float
    text: str

    @property
    def duration(self) -> float:
        return self.end - self.start

    @property
    def chars_per_second(self) -> float:
        if self.duration <= 0:
            return float("inf")
        return len(self.text.replace("\n", " ")) / self.duration


def _seconds(hours: str, minutes: str, seconds: str, millis: str) -> float:
    return int(hours) * 3600 + int(minutes) * 60 + int(seconds) + int(millis) / 1000


def parse_srt(content: str) -> list[Cue]:
    """Parse SRT text into cues, raising ValueError on malformed timing."""
    cues: list[Cue] = []
    blocks = re.split(r"\n\s*\n", content.strip())
    for position, block in enumerate(blocks, start=1):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue
        timing_at = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if timing_at is None:
            raise ValueError(f"Block {position} has no timing line")
        match = TIME_RE.search(lines[timing_at])
        if not match:
            raise ValueError(f"Block {position} has invalid timing: {lines[timing_at]}")
        start = _seconds(*match.groups()[:4])
        end = _seconds(*match.groups()[4:])
        text = "\n".join(lines[timing_at + 1 :]).strip()
        cues.append(Cue(index=len(cues) + 1, start=start, end=end, text=text))
    return cues


def check_cues(
    cues: list[Cue],
    *,
    max_line_chars: int = 42,
    max_cps: float = 20.0,
    min_duration: float = 0.8,
    max_gap: float = 1.5,
) -> list[str]:
    """Return human-readable warnings for a parsed caption track."""
    warnings: list[str] = []
    previous: Cue | None = None
    for cue in cues:
        if cue.end <= cue.start:
            warnings.append(f"Cue {cue.index}: end time is not after start time")
        if not cue.text:
            warnings.append(f"Cue {cue.index}: caption text is empty")
        for line in cue.text.splitlines():
            if len(line) > max_line_chars:
                warnings.append(
                    f"Cue {cue.index}: line has {len(line)} characters "
                    f"(limit {max_line_chars}): {line!r}"
                )
        if cue.duration < min_duration:
            warnings.append(
                f"Cue {cue.index}: duration {cue.duration:.2f}s is below "
                f"{min_duration:.2f}s"
            )
        if cue.chars_per_second > max_cps:
            warnings.append(
                f"Cue {cue.index}: reading speed {cue.chars_per_second:.1f} "
                f"chars/sec exceeds {max_cps:.1f}"
            )
        if previous is not None:
            if cue.start < previous.end:
                warnings.append(
                    f"Cue {cue.index}: overlaps cue {previous.index} by "
                    f"{previous.end - cue.start:.2f}s"
                )
            gap = cue.start - previous.end
            if gap > max_gap:
                warnings.append(
                    f"Cue {cue.index}: {gap:.2f}s gap after cue {previous.index} "
                    f"(limit {max_gap:.2f}s)"
                )
        previous = cue
    return warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("srt", type=Path, help="Path to an .srt caption file")
    parser.add_argument("--max-line-chars", type=int, default=42)
    parser.add_argument("--max-cps", type=float, default=20.0)
    parser.add_argument("--min-duration", type=float, default=0.8)
    parser.add_argument("--max-gap", type=float, default=1.5)
    args = parser.parse_args(argv)

    try:
        cues = parse_srt(args.srt.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    warnings = check_cues(
        cues,
        max_line_chars=args.max_line_chars,
        max_cps=args.max_cps,
        min_duration=args.min_duration,
        max_gap=args.max_gap,
    )
    print(f"Checked {len(cues)} cues in {args.srt}")
    if warnings:
        for warning in warnings:
            print(f"WARNING: {warning}")
        print(f"Result: {len(warnings)} warning(s)")
        return 1
    print("Result: OK - no caption warnings")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
