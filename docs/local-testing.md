# Local testing

Use `tools/check.py` for a dependency-free lifecycle check. Use the evaluator's
local simulator for full-game self-play. Local subprocesses are trusted
development only; official evaluation always launches the frozen Docker image.
Build the image before submission to catch missing files, imports, and runtime
downloads.
