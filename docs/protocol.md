# Participant protocol

The organizer sends `initialize`, repeated `act`, and `game_over` messages. The
agent replies `ready`, `action`, and `done`, echoing each request ID. Actions are
semantic JSON objects, not enumerated action IDs. Observations contain only the
agent's hand, public history, entitled private history, public hand sizes, and
the current action specification.
