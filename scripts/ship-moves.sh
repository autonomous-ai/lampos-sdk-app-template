#!/usr/bin/env bash
# Turn the moves you kept in Lamp School (school-moves/) into an app folder you can run and share:
#   scripts/ship-moves.sh [NAME]      # makes my-moves/ (or NAME/): moves/*.json, play_moves.py, a README
#   .venv/bin/python NAME/play_moves.py   # plays them on arrival, a tap or pet, or "show me a move"
set -euo pipefail
cd "$(dirname "$0")/.."
NAME="${1:-my-moves}"
ls school-moves/*.json >/dev/null 2>&1 || { echo "ship-moves.sh: no kept moves in school-moves/ yet: teach one in Lamp School (scripts/lamp-school.sh) and say \"good lamp\"." >&2; exit 2; }
mkdir -p "$NAME/moves"
cp school-moves/*.json "$NAME/moves/"
cp examples/lamp-school/play_moves.py "$NAME/play_moves.py"
.venv/bin/python "$NAME/play_moves.py" --list
cat > "$NAME/README.md" <<MSG
# $NAME

Moves taught in Lamp School, played by a small program on a trigger.

    .venv/bin/python $NAME/play_moves.py            # arrival, a tap or pet, or say "show me a move" (one move a minute at most)
    .venv/bin/python $NAME/play_moves.py --list     # the moves, and any the lamp would refuse
    .venv/bin/python $NAME/play_moves.py --play NAME_OF_A_MOVE

It is a plain program (grants: body; look for the arrival, hear for the phrase), not an installed app.
MSG
echo "app folder: $NAME/ ($(ls "$NAME/moves" | wc -l) move(s))"
