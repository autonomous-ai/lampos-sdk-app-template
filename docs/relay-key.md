# The relay key (the lamp's voice)

The relay key gives the virtual lamp a real voice. It stays on your machine, in a file only you can read.

```sh
tools/virtual-lamp-docker.sh keys set relay     # container, run in .vendor/lampOS/lampOS: a hidden prompt, kept in ~/.lampos-virtual/keys; do this before starting the lamp
lamp-sim keys set relay                         # Linux by hand: the same prompt (lamp-sim is in .vendor/lampOS/lampOS/target/debug)
```

Type or paste the key at the hidden prompt; never put it in a command line, a file in this folder, or git. **Without a key** the lamp still works: it moves,
lights, and hears typed lines (`lamp-sim hear "good night lamp" "$LAMP_DIR"`); it just has no voice of its own. Everything in steps 3 and 4 works without a key.

The key is also what `app/think.py` uses (see [your own program thinking](think.md)). Keys, pairing folders and codes never go in git (`.gitignore` keeps the usual ones out); the pairing lives in `LAMPOS_HOME`, outside this folder.
