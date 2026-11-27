# Storykeeper Voice Lab 0.1

A single-machine, experimental AI Dungeon Master for a 15–30 minute tavern mystery. This is a test harness, not a full D&D engine. It is intended for a consenting group of up to six adults on a private computer.

## macOS quick start

Install Python 3.11 via Homebrew if needed (use native architecture, not Rosetta on Apple Silicon):

```sh
brew install python@3.11
cd storykeeper
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
nano .env
```

Create an API key at https://platform.openai.com/api-keys and enable API billing/credits as needed. Set `OPENAI_API_KEY` in `.env`. Never share the key or commit `.env`. The default models are configurable; verify they are available to your API project. Start the app:

```sh
python -m uvicorn app:app --host 127.0.0.1 --port 8765
```

Open http://127.0.0.1:8765 in Chrome (recommended for the first test) or another modern browser with AudioWorklet support. Allow microphone access when prompted. Keep the terminal open. Use Control-C to shut down. The loopback-only service has no authentication; do not bind it to a LAN or expose it publicly. Use one browser tab and one session at a time.

## Stage A: test without speaker recognition

1. Register three or four players and characters (nickname is fine).
2. Select a character in **Speaker override**. Click **Begin adventure** (uses the prepared scenario).
3. Try a typed turn to verify text and AI-generated speech. If autoplay is blocked, click the audio control's play button.
4. Obtain everyone's consent, enable microphone, and leave response mode on **Manual**. Record, speak, stop/submit. Change speaker override as needed. Ask for a check and report physical dice results. For example, “I rolled a fourteen.”
5. Change to **Open mic — say Dungeon Master first**, and test the wake phrase at the beginning of each submitted utterance, including replies and dice reports. Normal table talk may be transcribed but does not prompt a response. The model is not given ignored utterances as history. Use a quiet room and one speaker at a time. Try automatic mode only to compare responsiveness.

## Stage B: experimental local voice recognition

Stop the server with Control-C. In the same activated virtual environment:

```sh
python -m pip install -r requirements-speaker.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8765
```

This installs PyTorch, torchaudio and SpeechBrain (large dependencies). The first enrollment downloads ECAPA-TDNN pretrained model files from Hugging Face. These are generic model weights, not anyone's voice profile. This dependency combination is proposed for Python 3.11 and has not been installed or validated on the target Mac.

Register players again. Check the voice enrollment consent only for participants who opt in. Set response mode to Manual before enrollment. Select each player, record a natural 20–30 second introduction, then Stop / submit. The player must speak alone. Use “My name is …, I am playing …, and my character wants …” and a free-form description. Select Auto-match / unknown in Speaker override afterward.

When automatic matching is active, each submitted utterance is compared against enrolled profiles. For a player who declines biometric processing, use manual speaker override for their turns, or disable speaker matching for the entire table by skipping enrollment. Do not use automatic matching on people who have not agreed to this processing. The score and runner-up margin are experimental cosine similarities, not probabilities. A short or ambiguous sample should be reported as Unknown speaker. Thresholds in `.env` are starting points, not validated thresholds. Re-start the application after editing them (re-enrollment is required). Overlapping speakers are not reliably recognized or separated.

## Test sequence and pass criteria (proposed)

- Use the same mic and placement for enrollment and gameplay. Start with three adults, increase to six only after a successful trial.
- In manual mode, test 10 ordinary utterances per player, randomized order; record actual and predicted character, including unknown. Target at least 90% correct on clear speech and no confident incorrect attribution of dice rolls; unknown is preferable to wrong. This is an engineering goal, not a performance claim.
- Test whispered speech, accents, short responses, cross-talk, changes of seat and table noise separately. Mark ambiguous or wrong attributions. For dice rolls use a full phrase, e.g. “Dungeon Master, Rowan rolled fourteen.”
- In addressed mode, try 10 table-discussion segments and 10 directly addressed segments; target zero unwanted responses and at least 9 correctly triggered responses. Adjust threshold and silence settings. A simple prefix match is used; it may fail on transcription variations.
- Record the latency in the UI and note the time from speech ending to audio starting. Aim for a median under five seconds, not yet measured. Audio processing is serial; the prototype discards new capture while a request or narration is active. Interrupt by clicking Stop narration. This is not full-duplex conversational audio.
- Run the tavern mystery for 15–30 minutes and record how many times the host had to intervene. Ask players whether the game was enjoyable and whether they could understand what to do.
- Export the transcript JSON only if everyone agrees. End game & clear session, then close the server.

## What's in this build

- FastAPI backend, plain HTML/JavaScript UI and browser PCM recording (AudioWorklet).
- Manual, wake-phrase and automatic modes, simple energy-based end-of-speech detection; manual override and typed fallback.
- OpenAI transcription, Responses API for DM narration and speech API for playback. `store=False` on Responses requests is not a promise of zero provider retention.
- Optional SpeechBrain ECAPA-TDNN voice embeddings; no voice cloning.
- A prepared mystery and bounded conversational history (last 30 turns/messages, not a full authoritative game engine). No formal dice validation, HP, inventory, combat, turn queue, persistent game state or maps.
- In-memory session data. No application-managed recording files. Multipart upload libraries may temporarily spool large uploads to the OS temp directory; uploads are not intended to persist. API audio and game text are sent to OpenAI for processing; local enrollment audio is not sent to OpenAI. Side talk in open mic mode can be sent for transcription even if it produces no DM reply. Microphone mute stops future capture; it cannot retract a request already submitted. Clear session removes app-held profiles and transcript, not exports or provider logs. Avoid private conversations with the mic active.
- No authentication, no multi-user browser support, no encrypted local storage, no production deployment. Bind only to localhost.

## Offline checks

```sh
python -m pip install pytest httpx
python -m pytest -q
```

The included seven offline tests passed in the development environment. JavaScript syntax and Python compilation were checked. The OpenAI SDK was not available in the offline test runtime, so the tests use mocked DM/voice functions; no live API, browser microphone, macOS dependency install, or trained speaker recognition was verified. The package is a starting prototype, not an end-to-end validated release.

## References

- https://developers.openai.com/api/docs/guides/speech-to-text
- https://developers.openai.com/api/docs/guides/text-to-speech
- https://developers.openai.com/api/docs/guides/text
- https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb
- https://platform.openai.com/pricing/

## Collaboration

See [AGENTS.md](AGENTS.md), [CONTRIBUTING.md](CONTRIBUTING.md), and the [roadmap](docs/roadmap.md).
