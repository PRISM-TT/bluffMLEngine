# Local testing

Use `tools/check.py` for a dependency-free lifecycle check. Use the evaluator's
local simulator for full-game self-play. Local subprocesses are trusted
development only; official evaluation always launches the frozen Docker image.
Build the image before submission to catch missing files, imports, and runtime
downloads.

Run `python tools/check_contract.py` to check both Python and TypeScript
committed contract hashes, and `python -m pytest` for SDK regressions.
The TypeScript starter declares its Node typings and uses a lockfile:

```sh
cd templates/typescript
npm ci
npm test
```

The tests cover finite JSON checkpoints and the eight-player/eight-deck
lifecycle. Docker builds use `npm ci` and compile within the image, then
remove build-only dependencies. The organizer's `evaluation/verify_cpu.py`
can verify this starter alongside the benchmark and other participants.
