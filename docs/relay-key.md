# The relay key (the lamp's voice)

The relay key gives the virtual lamp a real voice. The easy way: put it in `.env` (`cp .env.example .env`, then `RELAY_KEY=...`, or tell your agent to) and run `scripts/lamp.sh`: it stores the key in `~/.lampos-virtual/keys` at every start. `.env` is gitignored and stays as it is. The prompt below is the other way, with nothing in a file of this folder.

```sh
scripts/lamp.sh --build keys set relay   # container, in the template's folder: builds the image if needed, then a hidden prompt
scripts/lamp.sh keys set relay           # the same prompt on an image already built; run it again to change the key
lamp-sim keys set relay                         # Linux by hand: the same prompt (lamp-sim is in .vendor/lampOS/lampOS/target/debug)
```

Run the key line **on its own**: a pasted next line would be taken as the key (it is not checked, and the voice later says "refused this lamp's key"). You set it once per computer; it is kept in `~/.lampos-virtual/keys`, and a key set while the lamp runs is read at its next start. Type or paste the key at the hidden prompt, or put it in `.env` (the one file in this folder meant for it: gitignored, never committed); never put it in a command line or git. **Without a key** the lamp still works: it moves,
lights, and hears typed lines (`lamp-sim hear "good night lamp" "$LAMP_DIR"`); it just has no voice of its own. Everything in steps 3 and 4 works without a key.

**Set the key before you start the lamp.** The lamp reads it only when it starts: a key set while it runs is stored but not used, and the lamp stays silent. Edit `.env`, then Ctrl-C the lamp and start it again with `scripts/lamp.sh` (seconds, no `--build`: it stores the changed key first), then pair again (a restarted lamp has a new identity). The start says whether the real voice started or the stand-in voice did.

The key is also what `app/think.py` uses (see [your own program thinking](think.md)). Keys, pairing folders and codes never go in git (`.gitignore` keeps the usual ones out, `.env` included); the pairing lives in `LAMPOS_HOME`, outside this folder.
