#!/bin/sh
# Gemini room guest runner. Runs inside the room VM as root, started by the boot unit as:
#   sh /run/groom/run.sh <input device>
# POSIX sh, ASCII, LF. Every path ends with a power off (trap on EXIT).
# Input: the tar on the input device (run.sh, job.env, task.md, files/...).
# Output: a ustar tar on the output device (meta.txt, agy-out.txt, agy-err.txt, files/...).

W=/run/groom
IN="$1"
J=/home/room/job
O="$W/out/files"

finish() {
  sync
  systemctl poweroff
}
trap finish EXIT
trap 'exit 1' HUP INT TERM

# 1. unpack the whole input tar and read the job values
[ -b "$IN" ] || exit 1
tar -xf "$IN" -C "$W" || exit 1
[ -f "$W/job.env" ] || exit 1
. "$W/job.env"
case "$RUN_ID" in
  *[!0-9a-f]*|"") exit 1 ;;
esac
[ "${#RUN_ID}" -eq 32 ] || exit 1
for V in "$MAX_MINUTES" "$PRINT_TIMEOUT_MIN" "$OUT_BYTES" "$OUT_FILES" "$OUT_FILE_BYTES" "$LOG_BYTES"; do
  case "$V" in
    *[!0-9]*|"") exit 1 ;;
  esac
done

# 2. output device = the one block device whose size is exactly OUT_BYTES
OUTDEV=$(lsblk -bdnpo NAME,SIZE | awk -v s="$OUT_BYTES" '$2 == s {print $1}')
COUNT=$(printf '%s\n' "$OUTDEV" | grep -c .)
[ "$COUNT" -eq 1 ] || exit 1
[ -b "$OUTDEV" ] || exit 1
[ "$OUTDEV" != "$IN" ] || exit 1

# 3. fresh job folder owned by the room user, with the hash list taken right after the copy
rm -rf "$J"
mkdir -p "$J" || exit 1
if [ -d "$W/files" ]; then
  cp -R "$W/files/." "$J/" || exit 1
fi
chown -R room:room "$J" || exit 1
cd "$J" || exit 1
find . -type f -exec sha256sum {} + | sort > "$W/before.txt"

# 4. agy as the room user (only $AGY_ARGS is left unquoted so it splits into words)
START=$(date -u +%Y%m%dT%H%M%SZ)
RC=0
runuser -u room -- timeout -k 30 $((MAX_MINUTES*60)) agy -p "$(cat "$W/task.md")" $AGY_ARGS \
  --print-timeout "${PRINT_TIMEOUT_MIN}m" > "$W/agy-out.txt" 2> "$W/agy-err.txt" || RC=$?
END=$(date -u +%Y%m%dT%H%M%SZ)
# nothing the room user started may keep changing files while they are collected
pkill -KILL -u room
sleep 1

# 5. changed or new regular files only (links are never followed), size and count capped
rm -rf "$W/out"
mkdir -p "$O" || exit 1
find . -type f -links 1 -size "-$((OUT_FILE_BYTES+1))c" ! -path './.git/*' ! -path './.gemini/*' \
  ! -path '*/__pycache__/*' ! -name '*.pyc' | sort > "$W/after.txt"
NFILES=0
TRUNC=0
while IFS= read -r F; do
  S=$(sha256sum "$F") || continue
  if grep -qxF "$S" "$W/before.txt"; then
    continue
  fi
  if [ "$NFILES" -ge "$OUT_FILES" ]; then
    TRUNC=1
    break
  fi
  D=$(dirname "$F")
  mkdir -p "$O/$D" || continue
  cp -P "$F" "$O/$F" || continue
  NFILES=$((NFILES+1))
done < "$W/after.txt"

# 6. logs cut to LOG_BYTES, then meta.txt
head -c "$LOG_BYTES" "$W/agy-out.txt" > "$W/out/agy-out.txt"
head -c "$LOG_BYTES" "$W/agy-err.txt" > "$W/out/agy-err.txt"
for L in agy-out.txt agy-err.txt; do
  if [ "$(wc -c < "$W/$L")" -gt "$LOG_BYTES" ]; then
    TRUNC=1
  fi
done
printf 'RUN_ID=%s\nRC=%s\nSTART=%s\nEND=%s\nNFILES=%s\nTRUNCATED=%s\n' \
  "$RUN_ID" "$RC" "$START" "$END" "$NFILES" "$TRUNC" > "$W/out/meta.txt"

# 7. one ustar tar onto the output device, then power off (trap)
tar -cf "$OUTDEV" --format=ustar -C "$W/out" .
exit 0
