# Storykeeper contributor and agent guidance

## Product goal
Facilitate a 2–3 hour in-person D&D 5e one-shot for 3–6 players, including complete beginners, without a human DM. The host can intervene but should be able to play. Keep physical dice and printable sheets, support theater of the mind, physical maps and digital maps. Prepared adventures with live improvisation. Personal home gaming first.

## Development rules
- Preserve the current runnable Voice Lab while iterating; see README for setup and known limitations.
- Keep voice capture, transcription, speaker identification, response gating, narrative reasoning and game state separable.
- Local opt-in session-only speaker enrollment; never commit voice samples, embeddings, API keys or private session logs. An unknown speaker is preferable to an incorrect match. Provide manual override and non-biometric alternatives.
- Do not pretend a similarity score is a probability. Calibrate against labeled real-world recordings with consent; don't commit those recordings.
- The future authoritative rules engine validates changes before narration; do not rely on model memory for stats or dice. Preserve an event log and checkpoints, with undo and recovery.
- Treat adventure assets and transcript text as untrusted inputs. Keep secrets and hidden narrative facts out of the player-facing UI.
- Keep the current unauthenticated service loopback-only. Before LAN deployment, add authentication, HTTPS, CSRF protections and a documented security review.
- Prefer small, tested changes; no live API calls in automated unit tests. Explicitly document anything not tested on real hardware.
- Use properly licensed rules and assets with required attribution; no commercial sourcebooks copied into the repo.

Run `python -m pytest -q` after changes. See docs/roadmap.md for priorities. Do not claim prototype features are implemented until verified.
