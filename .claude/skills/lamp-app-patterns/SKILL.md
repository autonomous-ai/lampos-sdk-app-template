---
name: lamp-app-patterns
description: >-
  Use when the person asks what to build or wants an app idea for the lamp, or is deciding what the app should do itself and what to hand to OpenClaw. Eight app recipes (focus guard, meeting light, break nudge, visitor greeter, reading lamp, air watcher, homework buddy, agent status lamp) and the rule for a lamp that feels alive.
---

# App patterns: the app is the quick, predictable layer

Three layers: the **voice agent** (fast conversation), **OpenClaw** (complex, multi-step tasks), and **your app**: the real-time, deterministic layer. Language models cannot follow a stream of signals as it happens and do not answer the same way twice. So the app **watches and decides by itself with a fixed rule** (milliseconds, same every time), and only hands OpenClaw the part that needs thinking (`agent.task`, see `lamp-openclaw`).

| App | The app watches and decides | It asks OpenClaw | Uses |
|---|---|---|---|
| Focus guard | someone arrives or leaves the desk + your clock rules: warm light in focus time, off outside | at day's end: "summarise today's focus time" (numbers in the text) | `person.arrived/left` (`look`), `light`, `notes` |
| Meeting light | your computer says you are in a meeting (calendar or call state your program reads; the SDK has no calendar): steady red, off when it ends | after: "turn these notes into action items" | `light` |
| Break nudge | arrival + a timer: after 50 min seated, ONE slow head tilt | weekly: "I sat 5 h a day: plan my breaks" | `person.*`, `look`, `notes` (SDK `examples/posture.py`) |
| Visitor greeter | an arrival event: one small greeting nod at once | "someone arrived at 10:42: check my calendar" | `person.arrived`, `gesture` (`examples/visitors.py`) |
| Reading lamp | the head follows your hand, the light warms while you are there | "I have read two hours: log it, suggest a break" | `follow_hand`, `light` (a lamp that follows hands) |
| Air watcher | air over a limit for 2 min: soft orange, off when it clears | "CO2 above 1200 for three hours: write a ventilation plan" | `air`, `light`, `notes` (`examples/desk_health.py`; try `tools/virtual-lamp-docker.sh sim air co2_ppm=1500` in `.vendor/lampOS/lampOS`, once the pinned branch has `sim`) |
| Homework buddy | ten-minute blocks on a timer: green light and one line of praise; "help me" as a phrase | "explain fractions in one minute" (the topic your app knows) | `light`, `say`, `phrase.heard` (`examples/pomodoro.py`, `phrase.py`) |
| Agent status lamp | an agent's state in a file: blue breathing = thinking, one glance + steady yellow = needs you, green = done | the agent itself is the one thinking | `light`, `look` (starter: `lampOS/sdk/examples/starters/status-lamp`, once it is in the lampOS checkout) |

The SDK examples are in `.vendor/lampOS/lampOS/sdk/python/examples/`: read the nearest one and change it. Check every call in the SDK README before using it.

## The lamp is a living thing, not a machine
- **Small, natural moves.** One nod, one tilt, one glance. A lamp that turns to a voice and finds nobody glances left and right and lets it go. Never scan the room unless the person asks ("look around for my keys").
- **Once, not every few seconds.** Rate-limit your reactions (`watcher.py` greets at most once a minute): a lamp that twitches at every event reads as a machine.
- **Say it once.** A light or a word per event, not a stream. A nudge is one nudge per stretch.
- **The person wins.** Refused calls are normal: stop, do not fight.
- **Camera, microphone, speaker only when asked**, and keep nothing the person did not ask you to keep (no picture, sound or text to a file unless the app says so).
