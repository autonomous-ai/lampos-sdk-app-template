# The relay key (the lamp's voice)

The relay key gives the virtual lamp a real voice. It stays on your machine, in a file only you can read.

```sh
tools/virtual-lamp-docker.sh --build keys set relay   # container, in .vendor/lampOS/lampOS: builds the image if needed, then a hidden prompt (the quick start's step 2)
tools/virtual-lamp-docker.sh keys set relay           # the same prompt on an image already built; run it again to change the key
lamp-sim keys set relay                         # Linux by hand: the same prompt (lamp-sim is in .vendor/lampOS/lampOS/target/debug)
```

Run the key line **on its own**: a pasted next line would be taken as the key (it is not checked, and the voice later says "refused this lamp's key"). You set it once per computer; it is kept in `~/.lampos-virtual/keys`. Type or paste the key at the hidden prompt; never put it in a command line, a file in this folder, or git. **Without a key** the lamp still works: it moves,
lights, and hears typed lines (`lamp-sim hear "good night lamp" "$LAMP_DIR"`); it just has no voice of its own. Everything in steps 3 and 4 works without a key.

**Set the key before you start the lamp.** The lamp reads it only when it starts: a key set while it runs is stored but not used, and the lamp stays silent. Then stop it (Ctrl-C), start it again (no `--build`: seconds), and pair again, since a restarted lamp has a new identity. Its start says which voice it took: `real voice started` means the key is in use; `... using the stand-in voice` means it found none.

The key is also what `app/think.py` uses (see [your own program thinking](think.md)). Keys, pairing folders and codes never go in git (`.gitignore` keeps the usual ones out); the pairing lives in `LAMPOS_HOME`, outside this folder.
