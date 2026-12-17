#!/usr/bin/env bash
# Install the Roro Jonggrang skills for one or more AI harnesses.
set -euo pipefail

usage() {
  cat <<'TXT'
Usage: bash install.sh [--target NAME]... [--project DIR] [--force] [--dry-run] [--uninstall]

Targets:
  agents    .agents/skills   Codex, opencode, Gemini CLI, Antigravity, Cursor, Copilot, Devin/Windsurf
  claude    .claude/skills   Claude Code
  all       both of the above (default)

Options:
  --project DIR   install into a project instead of your home directory
  --force         replace a skill that exists and differs
  --dry-run       show what would happen, change nothing
  --uninstall     remove these skills (a modified copy is kept unless --force)
TXT
}

src=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/skills
root=$HOME force=0 dry=0 remove=0 targets=()
while [ $# -gt 0 ]; do
  case $1 in
    --target)  [ $# -ge 2 ] || { usage >&2; exit 2; }; targets+=("$2"); shift 2 ;;
    --project) [ $# -ge 2 ] || { usage >&2; exit 2; }; root=$2; shift 2 ;;
    --force) force=1; shift ;;
    --dry-run) dry=1; shift ;;
    --uninstall) remove=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done
[ ${#targets[@]} -gt 0 ] || targets=(all)
[ -d "$root" ] || { echo "not a directory: $root" >&2; exit 2; }

folders=()
for t in "${targets[@]}"; do
  case $t in
    agents) folders+=(.agents/skills) ;;
    claude) folders+=(.claude/skills) ;;
    all) folders+=(.agents/skills .claude/skills) ;;
    *) echo "unknown target: $t" >&2; usage >&2; exit 2 ;;
  esac
done

kept=0
for folder in "${folders[@]}"; do
  dest=$root/$folder
  for skill in "$src"/rj-*/; do
    skill=${skill%/}; name=${skill##*/}; to=$dest/$name
    same=0; exists=0
    if [ -e "$to" ] || [ -L "$to" ]; then
      exists=1
      diff -rq -x __pycache__ "$skill" "$to" >/dev/null 2>&1 && same=1
    fi
    if [ $remove = 1 ]; then
      [ $exists = 1 ] || continue
      if [ $same = 0 ] && [ $force = 0 ]; then echo "keep (modified)  $to"; kept=1; continue; fi
      echo "remove           $to"
      [ $dry = 1 ] || rm -rf -- "$to"
      continue
    fi
    if [ $same = 1 ]; then echo "up to date       $to"; continue; fi
    if [ $exists = 1 ] && [ $force = 0 ]; then echo "keep (differs)   $to"; kept=1; continue; fi
    echo "install          $to"
    [ $dry = 1 ] && continue
    mkdir -p "$dest"
    rm -rf -- "$to"
    cp -R "$skill" "$to"
    rm -rf -- "$to"/scripts/__pycache__
  done
done
if [ $kept = 1 ]; then echo "Some skills were kept. Use --force to replace or remove them."; exit 1; fi
[ $dry = 1 ] && echo "Dry run: nothing was changed."
exit 0
