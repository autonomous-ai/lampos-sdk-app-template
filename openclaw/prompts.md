# First things to ask OpenClaw

- "What does the lamp see and feel right now?" (`lamp_state`)
- "Light the lamp warm for five seconds, then say hello." (`lamp_light`, `lamp_say`)
- "Nod, then look a little to the left." (`lamp_gesture`, `lamp_look`; the body clamps to its reach)
- "Wait until someone arrives, then greet them." (`lamp_wait_for`, `lamp_events`). On the virtual lamp, make someone arrive with
  `lamp-sim people 0 "$LAMP_DIR"`, wait 6 s, then `lamp-sim people 1 "$LAMP_DIR"` (an arrival needs 5 s of nobody first).

A wrong argument name is answered with the right ones, so the agent corrects itself.
