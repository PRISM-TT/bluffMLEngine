import * as readline from "node:readline";

export const PROTOCOL_VERSION = "1.0";
export const RULESET_VERSION = "triad-bluff-v1";
export const MAX_PROTOCOL_LINE = 4 * 1024 * 1024;
export const MAX_CHECKPOINT = 1024 * 1024;
export type Json = null | boolean | number | string | Json[] | { [key: string]: Json };
export type Action = { type: "place"; card_refs: string[]; claimed_rank: string } | { type: "accept" } | { type: "challenge" };
export type Observation = { phase: "PLACE" | "CHALLENGE" | "FINISHED"; [key: string]: Json };
export const line = (value: unknown): string => {
  const encoded = JSON.stringify(value);
  if (Buffer.byteLength(encoded, "utf8") > MAX_PROTOCOL_LINE) throw new Error("protocol message exceeds 4 MiB line limit");
  return encoded;
};
export const send = (value: unknown): void => { process.stdout.write(line(value) + "\n"); };
export type Selector = (observation: Observation, state: Json) => [Action, Json];

export function runAgent(select: Selector): void {
  let state: Json = null;
  const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
  rl.on("line", (raw) => {
    if (Buffer.byteLength(raw, "utf8") > MAX_PROTOCOL_LINE) throw new Error("input line exceeds limit");
    let message: any;
    try { message = JSON.parse(raw); } catch { return; }
    if (message.protocol_version !== PROTOCOL_VERSION || typeof message.request_id !== "string" || typeof message.game_id !== "string") return;
    if (message.type === "initialize") {
      const players = message.config?.players ?? 4;
      const decks = message.config?.decks ?? 1;
      if (!Number.isInteger(players) || players < 4 || players > 8 || !Number.isInteger(decks) || decks < 1 || decks > 8 ||
          !Number.isInteger(message.seat) || message.seat < 0 || message.seat >= players || message.ruleset !== RULESET_VERSION) return;
      state = null;
      send({ type: "ready", request_id: message.request_id, agent_state: state });
    } else if (message.type === "act") {
      const [action, next] = select(message.observation, message.agent_state ?? state);
      if (Buffer.byteLength(JSON.stringify(next), "utf8") > MAX_CHECKPOINT) throw new Error("checkpoint exceeds limit");
      state = next;
      send({ type: "action", request_id: message.request_id, action, agent_state: next });
    } else if (message.type === "game_over") {
      send({ type: "done", request_id: message.request_id });
      rl.close();
    }
  });
}
