#!/usr/bin/env bash
# Enlaza cada skill de este repo en ~/.claude/skills para que Claude Code la cargue.
set -euo pipefail

repo="$(cd "$(dirname "$0")" && pwd)"
destino="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
mkdir -p "$destino"

for carpeta in "$repo"/skills/*/; do
  carpeta="${carpeta%/}"
  nombre="$(basename "$carpeta")"
  enlace="$destino/$nombre"

  if [ ! -f "$carpeta/SKILL.md" ]; then
    echo "  omitida  $nombre (no tiene SKILL.md)"
  elif [ -L "$enlace" ] && [ "$(readlink "$enlace")" = "$carpeta" ]; then
    echo "  ya está  $nombre"
  elif [ -e "$enlace" ] || [ -L "$enlace" ]; then
    echo "  OJO      $nombre: ya existe $enlace y no apunta a este repo; no se tocó" >&2
  else
    ln -s "$carpeta" "$enlace"
    echo "  enlazada $nombre"
  fi
done
