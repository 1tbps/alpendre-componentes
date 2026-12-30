#!/usr/bin/env bash
# Gera os .deb de todos os componentes que não precisam ser compilados (Architecture: all).
# Servem para qualquer distribuição. Os alpendre-kwin-* saem do scripts/compilar-kwin.sh.
#   scripts/empacotar.sh <pasta-de-saída>
set -euo pipefail; umask 022
R=$(cd "$(dirname "$0")/.." && pwd); OUT=${1:?pasta de saída}; mkdir -p "$OUT"
for p in alpendre-cinnamon-tema alpendre-corporativo alpendre-cursores alpendre-etiqueta alpendre-grub-tema alpendre-icones alpendre-kde-tema alpendre-oh-my-bash alpendre-papeis-de-parede alpendre-plymouth alpendre-sem-breeze alpendre-teclado; do
  "$R/scripts/empacotar-raiz.sh" "$p" "$OUT"
done
"$R/scripts/empacotar-digitacao.sh" "$OUT"
