# Your own program does the thinking

OpenClaw is the lamp's brain in this template, but it is not needed for a lamp that thinks: your own program can ask a model and drive the lamp with the answer.
`app/think.py` is the smallest one: when a person arrives, it asks the model for a one-line hello that fits the time of day, and the lamp lights warm at once, says the line and nods.

```sh
.venv/bin/python -u app/think.py            # waits for a person to arrive (once a minute at most)
.venv/bin/python -u app/think.py --once     # one greeting now, then exit
```

It needs the team's relay key ([the relay key](relay-key.md)), which it reads from the same key file the virtual lamp's voice uses (`~/.lampos-virtual/keys/voice-keys.toml`, `[relay] key`; or `LAMPOS_VOICE_KEYS_FILE`).
The key is **never printed, logged or put in a command line**: it goes only to the relay, over https, as the lamp's own voice sends it. Do the same in your own code: read it from the file, send it as the bearer token, keep it out of `print`.

How it asks, so you can change it (`ask()` and `greeting()` in the file):
- the relay's chat is OpenAI-compatible: `POST https://campaign-api.autonomous.ai/api/v1/ai/v1/deepseek/chat/completions`, `Authorization: Bearer <key>`, a JSON body with `model` `deepseek-flash`, `messages`, `stream: false` and `thinking: {"type": "disabled"}` (an answer now, not a long think);
- it sends its own `User-Agent`: the relay's edge refuses Python's default one (403, "error code: 1010");
- the call runs off the event loop (`asyncio.to_thread`), so the lamp keeps answering while the model thinks (about a second);
- the lamp's light comes at once, before the model answers: the lamp noticed. If the relay is down or refuses the key, the program says so (without the key) and the lamp stays quiet;
- the model's line is cut to one short line, so a long or marked-up answer is not read out.

Change `greeting()` for another reaction, or call `ask(relay, system, user)` from your own handlers (a sound, the air, a note) and drive the lamp with the answer.
