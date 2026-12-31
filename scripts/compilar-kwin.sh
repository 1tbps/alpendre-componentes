#!/usr/bin/env bash
# Compila os componentes do KWin contra o KWin instalado NESTE sistema e gera os .deb.
# Roda dentro do container da distribuição (IMAGEM do destinos/<destino>.env), como root:
#   scripts/compilar-kwin.sh <destinos/X.env> <pasta-de-saída>
# Os pacotes dependem da versão exata do kwin-wayland: a cada versão nova do Plasma na
# distribuição, rode a publicação de novo. A versão do pacote leva a do KWin inteira, com a revisão da
# distribuição (2026.12.11+kwin6.7.4-3): sem a revisão, o pacote recompilado para o 6.7.4-3 teria o
# mesmo nome do feito para o 6.7.4-2 e o apt-publicar.sh o pularia como "já publicado".
# Cada um é independente: se um não compilar, o outro segue (aviso no log e saída 1).
set -uo pipefail; umask 022
R=$(cd "$(dirname "$0")/.." && pwd); . "${1:?destino}"; OUT=${2:?pasta de saída}; mkdir -p "$OUT"
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq && apt-get install -y -qq --no-install-recommends kwin-wayland $KWIN_DEPS >/dev/null \
  || { echo "ERRO: as ferramentas de compilação não instalaram"; exit 1; }
kwin=$(dpkg-query -W -f '${Version}' kwin-wayland)
kwin_sem_epoca=${kwin#*:}   # 4:6.7.4-2+b1 -> 6.7.4-2+b1

# O KWin acha a decoração pelo nome do arquivo. Até 23/12/2026 os padrões do Alpendre pediam
# org.kde.sierrabreezeenhanced, que não existia, e as janelas saíam com o Breeze. O link atende quem já
# entrou no sistema (o nome antigo fica guardado em ~/.config/kdedefaults/kwinrc), e a conferência
# não deixa o nome pedido pelo alpendre-kde-tema se separar de novo do arquivo.
botoes_conferir() {  # pasta-do-pacote
  local so pasta pedido
  so=$(find "$1" -name sierrabreezeenhanced.so -path '*/org.kde.kdecoration3/*')
  [ -n "$so" ] || { echo "ERRO: o plugin sierrabreezeenhanced.so não está no pacote" >&2; return 1; }
  pasta=$(dirname "$so")
  ln -s sierrabreezeenhanced.so "$pasta/org.kde.sierrabreezeenhanced.so" || return 1
  for pedido in $(sed -n 's/^library=//p' "$R/packages/alpendre-kde-tema/raiz/etc/xdg/kwinrc" \
      "$R"/packages/alpendre-kde-tema/raiz/usr/share/plasma/look-and-feel/*/contents/defaults | sort -u); do
    [ -f "$pasta/$pedido.so" ] || { echo "ERRO: o alpendre-kde-tema pede a decoração $pedido, que não existe" >&2; return 1; }
  done
  # O nome na lista das Configurações: com outro no alpendre-kde-tema, nenhuma decoração aparece marcada
  local nome; nome=$(sed -n 's/^ *"Name": "\(.*\)",$/\1/p' "$R/packages/alpendre-kwin-botoes/fonte/sierrabreezeenhanced.json")
  for pedido in "$R/packages/alpendre-kde-tema/raiz/etc/xdg/kwinrc" \
      "$R"/packages/alpendre-kde-tema/raiz/usr/share/plasma/look-and-feel/*/contents/defaults; do
    grep -qx "theme=$nome" "$pedido" || { echo "ERRO: $pedido não pede a decoração pelo nome $nome" >&2; return 1; }
  done
}

compilar() {  # nome
  local nome=$1 T; T=$(mktemp -d)
  local VER; VER=$(sed -n 's/^Version: *//p' "$R/packages/$nome/DEBIAN/control")+kwin$kwin_sem_epoca
  cmake -S "$R/packages/$nome/fonte" -B "$T/b" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr -DBUILD_TESTING=OFF >/dev/null \
    && cmake --build "$T/b" -j"$(nproc)" >/dev/null \
    && DESTDIR="$T/pkg" cmake --install "$T/b" >/dev/null || return 1
  if [ "$nome" = alpendre-kwin-botoes ]; then botoes_conferir "$T/pkg" || return 1; fi
  if [ -d "$R/packages/$nome/raiz" ]; then cp -a "$R/packages/$nome/raiz/." "$T/pkg/" || return 1; fi
  mkdir -p "$T/pkg/DEBIAN" "$T/pkg/usr/share/doc/$nome"
  local s; for s in preinst postrm; do  # só o alpendre-kwin-botoes tem
    [ ! -f "$R/packages/$nome/DEBIAN/$s" ] || install -m 755 "$R/packages/$nome/DEBIAN/$s" "$T/pkg/DEBIAN/$s" || return 1
  done
  cp "$R/packages/$nome/fonte/LICENSE" "$T/pkg/usr/share/doc/$nome/copyright"
  {
    sed "s/^Version: .*/Version: $VER/; /^Description:/,\$d" "$R/packages/$nome/DEBIAN/control"
    echo "Depends: kwin-wayland (= $kwin)"
    echo "Installed-Size: $(du -sk "$T/pkg" | cut -f1)"
    sed -n '/^Description:/,$p' "$R/packages/$nome/DEBIAN/control"
    echo " Compilado para o KWin $kwin (precisa ser recompilado a cada versão do Plasma)."
  } > "$T/pkg/DEBIAN/control"
  dpkg-deb --root-owner-group -Zxz --build "$T/pkg" "$OUT/${nome}_${VER}_amd64.deb" >/dev/null || return 1
  rm -rf "$T"; echo "OK: $OUT/${nome}_${VER}_amd64.deb"
}

# Estilo de aplicativo (botões, abas): também compilado, mas contra o Qt e não contra o KWin. Serve para o Qt
# da compilação em diante, então só sai de novo quando a versão dele subir, e não a cada Plasma.
estilo() {
  local nome=alpendre-estilo-aplicativo T; T=$(mktemp -d)
  local P=$R/packages/$nome VER QT KF pedido
  VER=$(sed -n 's/^Version: *//p' "$P/DEBIAN/control")
  QT=$(dpkg-query -W -f '${Version}' libqt6widgets6 | grep -oE '^[0-9]+\.[0-9]+') || return 1
  KF=$(dpkg-query -W -f '${Version}' libkf6windowsystem6 | grep -oE '^([0-9]+:)?[0-9]+\.[0-9]+') || return 1
  cmake -S "$P/fonte" -B "$T/b" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr >/dev/null \
    && cmake --build "$T/b" -j"$(nproc)" >/dev/null \
    && DESTDIR="$T/pkg" cmake --install "$T/b" --strip >/dev/null || return 1
  # o estilo pedido pelo alpendre-kde-tema tem de existir, senão os programas saem com o Breeze
  for pedido in $(sed -n 's/^widgetStyle=//p' "$R/packages/alpendre-kde-tema/raiz/etc/xdg/kdeglobals" \
      "$R"/packages/alpendre-kde-tema/raiz/usr/share/plasma/look-and-feel/*/contents/defaults | sort -u); do
    grep -q "\"$pedido\"" "$P/fonte/alpendre.json" || { echo "ERRO: o alpendre-kde-tema pede o estilo $pedido, que não existe" >&2; return 1; }
  done
  mkdir -p "$T/pkg/DEBIAN"
  {
    sed '/^Description:/,$d' "$P/DEBIAN/control"
    echo "Depends: kde-style-breeze, libqt6widgets6 (>= $QT), libkf6windowsystem6 (>= $KF)"
    echo "Recommends: alpendre-kwin-vidro"
    echo "Installed-Size: $(du -sk "$T/pkg" | cut -f1)"
    sed -n '/^Description:/,$p' "$P/DEBIAN/control"
  } > "$T/pkg/DEBIAN/control"
  dpkg-deb --root-owner-group -Zxz --build "$T/pkg" "$OUT/${nome}_${VER}_amd64.deb" >/dev/null || return 1
  rm -rf "$T"; echo "OK: $OUT/${nome}_${VER}_amd64.deb"
}

falhou=0
estilo || { echo "AVISO: alpendre-estilo-aplicativo não compilou"; falhou=1; }
for p in alpendre-kwin-cantos alpendre-kwin-botoes alpendre-kwin-vidro; do
  compilar "$p" || { echo "AVISO: $p não compilou para o KWin $kwin"; falhou=1; }
done
exit $falhou
