# Lo común de editar-toma.sh y animar-imagen.sh: cotizar, esperar el sí, generar una sola vez y descargar. No se corre solo.
uuid='[0-9a-f]\{8\}-[0-9a-f]\{4\}-[0-9a-f]\{4\}-[0-9a-f]\{4\}-[0-9a-f]\{12\}'
campo() { python3 -c 'import json,sys
d = json.load(sys.stdin); d = d[0] if isinstance(d, list) else d
print(d.get(sys.argv[1]) or "")' "$1"; }

corre() {                                   # corre salida.mp4 <modelo> <parámetros…>
  local sal="$1" costo id="" url k err; shift
  costo="$(higgsfield generate cost "$@" --json | campo credits)"
  echo "Cuesta $costo créditos."
  if [ "${SI:-0}" != 1 ]; then echo "No se generó nada. Con su visto bueno, repítelo con SI=1."; return 0; fi
  if [ -n "${TOPE:-}" ] && ! python3 -c "import sys; sys.exit(0 if $costo <= $TOPE else 1)"; then
    echo "Pasa del tope de $TOPE créditos: no se generó." >&2; return 1
  fi
  err="$(mktemp)"
  for k in 1 2 3 4; do                      # solo se reintenta mientras no exista el trabajo: así nunca se cobra dos veces
    id="$(higgsfield generate create "$@" --json 2>"$err" | grep -o "$uuid" | head -1 || true)"
    [ -n "$id" ] && break
    grep -q 503 "$err" || { cat "$err" >&2; rm -f "$err"; return 1; }
    echo "Servidor ocupado, reintento $k"; sleep "${PAUSA:-20}"
  done
  rm -f "$err"
  [ -n "$id" ] || { echo "El servidor siguió ocupado: no se generó nada." >&2; return 1; }
  echo "Trabajo $id"
  for k in 1 2 3 4 5 6; do higgsfield generate wait "$id" --timeout 10m --quiet >/dev/null 2>&1 && break; sleep "${PAUSA:-20}"; done
  url="$(higgsfield generate get "$id" --json | campo result_url)"
  [ -n "$url" ] || { echo "Sin resultado todavía. Revisa con: higgsfield generate get $id" >&2; return 1; }
  curl -fsS -o "$sal" "$url" && echo "Listo: $sal"
}
