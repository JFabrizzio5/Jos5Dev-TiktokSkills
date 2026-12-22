#!/usr/bin/env bash
# Recorta una grabación del iPhone y la deja lista para la IA: SDR (las del iPhone vienen en HDR), 1080×1920, 30 cuadros, sin audio.
# Uso:  preparar-toma.sh grabacion.MOV salida.mp4 desde segundos [espejo]
# Empieza cuando la persona YA se ve: si al principio está tapada, la IA copia la pose de la referencia.
set -euo pipefail
[ $# -ge 4 ] || { sed -n '2,4p' "$0" >&2; exit 1; }
ent="$1"; sal="$2"; ini="$3"; dur="$4"; esp=""; [ "${5:-}" = espejo ] && esp="hflip,"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT; fuente="$ent"; corte=(-ss "$ini" -t "$dur")
hdr="$(ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 "$ent" | head -1 | tr -d ',')"
if [[ "$hdr" == arib-std-b67 || "$hdr" == smpte2084 ]]; then        # el convertidor de Apple hace bien el paso de HDR a SDR
  avconvert --source "$ent" --output "$tmp/sdr.mov" --preset Preset1920x1080 --start "$ini" --duration "$dur" --replace >/dev/null 2>&1
  fuente="$tmp/sdr.mov"; corte=(-t "$dur")
fi
ffmpeg -nostdin -v error -y "${corte[@]}" -i "$fuente" -vf "${esp}fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" -an \
  -c:v libx264 -crf 14 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart "$sal"
echo "$sal $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$sal") s"
