# Rules and evaluation

There are four players, a 52-card deck, batches of one to four cards, arbitrary
declared ranks, sealed challenge choices, clockwise challenge priority, and a
whole-pile pickup for the loser. The first three confirmed finishes score 5, 3,
and 2; the fourth scores 1. At the placement cap, remaining places share the
remaining points equally. Agent faults use deterministic legal fallbacks.

Event configuration can select 4–8 players, 1–8 decks, and a fixed reward for
each position. Initialization and observations expose that public configuration.
There are four copies of each rank per deck, while the maximum batch remains
four cards. See the Docker submission contract for deadlines, restarts, and
event-runtime fallback policy.
