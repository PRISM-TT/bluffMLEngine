"""Vendored Triad Bluff wire helpers.

This file intentionally has no import from the organizer checkout.
"""

from __future__ import annotations

import json
from typing import Any

PROTOCOL_VERSION = "1.0"
RULESET_VERSION = "triad-bluff-v1"
MAX_PROTOCOL_LINE = 4 * 1024 * 1024
MAX_CHECKPOINT = 1024 * 1024
MAX_STDERR_PER_GAME = 10 * 1024 * 1024
ORGANIZER_MSGS = ("initialize", "act", "game_over")
AGENT_MSGS = ("ready", "action", "done")


def make_request_id(game_id: str, counter: int) -> str:
    return f"{game_id}-d{counter}"


def build_initialize(game_id: str, seat: int, request_id: str, max_turns: int,
                     ruleset: str = RULESET_VERSION) -> dict[str, Any]:
    return {"type":"initialize","protocol_version":PROTOCOL_VERSION,"request_id":request_id,
            "game_id":game_id,"seat":seat,"ruleset":ruleset,"config":{"max_turns":max_turns}}


def build_act(game_id: str, request_id: str, observation: dict[str, Any],
              agent_state: Any = None) -> dict[str, Any]:
    return {"type":"act","protocol_version":PROTOCOL_VERSION,"request_id":request_id,
            "game_id":game_id,"observation":observation,"agent_state":agent_state}


def build_game_over(game_id: str, request_id: str, outcome: dict[str, Any],
                    final_observation: dict[str, Any]) -> dict[str, Any]:
    return {"type":"game_over","protocol_version":PROTOCOL_VERSION,"request_id":request_id,
            "game_id":game_id,"outcome":outcome,"final_observation":final_observation}


def build_ready(request_id: str, agent_state: Any = None) -> dict[str, Any]:
    return {"type": "ready", "request_id": request_id, "agent_state": agent_state}


def build_action(request_id: str, action: dict[str, Any], agent_state: Any = None) -> dict[str, Any]:
    return {"type": "action", "request_id": request_id, "action": action, "agent_state": agent_state}


def build_done(request_id: str) -> dict[str, Any]:
    return {"type": "done", "request_id": request_id}


def checkpoint_size(value: Any) -> int:
    return len(json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))


def is_checkpoint_ok(value: Any) -> bool:
    if value is None:
        return True
    try:
        return checkpoint_size(value) <= MAX_CHECKPOINT
    except (TypeError, ValueError):
        return False


def dumps_line(message: dict[str, Any]) -> str:
    line = json.dumps(message, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    if len(line.encode("utf-8")) > MAX_PROTOCOL_LINE:
        raise ValueError("protocol message exceeds 4 MiB line limit")
    return line


def validate_organizer_message(message: Any) -> str | None:
    if not isinstance(message, dict):
        return "message must be an object"
    if message.get("type") not in ORGANIZER_MSGS:
        return "unknown organizer message type"
    for key in ("protocol_version", "request_id", "game_id"):
        if not isinstance(message.get(key), str) or not message[key]:
            return f"missing or invalid {key}"
    if message["protocol_version"] != PROTOCOL_VERSION:
        return "unsupported protocol version"
    if message["type"] == "initialize" and (message.get("seat") not in range(4) or message.get("ruleset") != RULESET_VERSION):
        return "invalid initialize"
    if message["type"] == "act" and not isinstance(message.get("observation"), dict):
        return "act requires observation"
    if message["type"] == "game_over" and not isinstance(message.get("outcome"), dict):
        return "game_over requires outcome"
    return None


def validate_agent_response(message: Any, expected_type: str, request_id: str) -> str | None:
    if not isinstance(message, dict):
        return "response must be an object"
    if message.get("type") != expected_type:
        return f"expected {expected_type}"
    if message.get("request_id") != request_id:
        return "request id mismatch"
    if expected_type == "action" and not isinstance(message.get("action"), dict):
        return "action must be an object"
    if expected_type in {"action", "ready"} and not is_checkpoint_ok(message.get("agent_state")):
        return "oversized checkpoint"
    return None


def parse_line(line: str) -> tuple[Any | None, str | None]:
    if len(line.encode("utf-8")) > MAX_PROTOCOL_LINE:
        return None, "response exceeds line limit"
    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        local_seen: set[str] = set()
        for key, value in items:
            if key in local_seen:
                raise ValueError("duplicate json key")
            local_seen.add(key)
            result[key] = value
        return result
    try:
        return json.loads(line, object_pairs_hook=pairs), None
    except (json.JSONDecodeError, ValueError) as exc:
        if str(exc) == "duplicate json key":
            return None, "duplicate json key"
        return None, "response is not valid json"


def check_observation_shape(observation: Any) -> str | None:
    if not isinstance(observation, dict):
        return "observation must be an object"
    required = {"seat","phase","hand","hand_sizes","pending_claim","public_history","private_history","action_spec"}
    missing = required - set(observation)
    if missing:
        return f"observation missing keys: {sorted(missing)}"
    if any(token in json.dumps(observation) for token in ('"uid"', '"seed"', '"rng"')):
        return "observation leaks hidden state"
    return None
