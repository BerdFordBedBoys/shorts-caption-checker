# Contributing

Thanks for helping improve Shorts Caption Checker.

## Reporting a problem

Open an issue with:

- the smallest SRT sample that shows the problem
- the command you ran
- what you expected, and what happened instead

Please remove private or unpublished caption text from samples.

## Pull requests

1. Keep the tool dependency-free (Python standard library only).
2. Add or update a test for every behavior change.
3. Run the full check before opening the pull request:

```bash
python3 -m unittest -v
python3 caption_check.py example.srt
```

Small, focused pull requests are easiest to review and merge.
