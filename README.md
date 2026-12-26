# Shorts Caption Checker

A small, dependency-free Python tool that checks SRT captions for short-form
video readability before upload.

It catches common caption problems that make viewers swipe away:

- overlapping cues
- lines that are too long for a phone screen
- reading speed that is too fast (characters per second)
- cues that disappear too quickly
- long silent gaps between cues
- empty or malformed cues

## Usage

```bash
python3 caption_check.py example.srt
```

Example output:

```text
Checked 2 cues in example.srt
Result: OK - no caption warnings
```

Tune the limits for your channel style:

```bash
python3 caption_check.py captions.srt \
  --max-line-chars 38 \
  --max-cps 18 \
  --min-duration 1.0 \
  --max-gap 1.2
```

The command exits with status `0` when captions pass, `1` when warnings are
found, and `2` when the file cannot be read or parsed. That makes it easy to
use in a pre-upload checklist or CI job.

## Tests

```bash
python3 -m unittest
```

## Contributing

Issues and pull requests are welcome. Please include a small SRT sample that
shows the problem or the caption style you want supported.

## License

MIT
