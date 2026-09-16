# bluffSDK

The SDK is a standalone Python starter for Triad Bluff. Participants edit
`src/strategy.py`; the process lifecycle and structured wire protocol are already
implemented. It imports no organizer code and has no runtime dependency beyond
Python 3.11.

```bash
python tools/check.py
python tools/check_contract.py
python src/agent.py
```

The hook is `select_action(observation, agent_state) -> (action, checkpoint)`.
Use `place([...], rank)`, `challenge()`, and `accept()`. A placement's card count
comes from the selected references. Checkpoints are optional JSON values capped
at 1 MiB. See `docs/protocol.md`, `docs/quickstart.md`, and `docs/submission.md`.
