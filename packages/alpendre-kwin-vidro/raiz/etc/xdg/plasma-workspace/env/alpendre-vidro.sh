# Alpendre OS (KDE): com o efeito de vidro instalado, os padrões dele (/usr/share/alpendre/kwin-vidro/kwinrc)
# valem antes dos do /etc/xdg. Sem o plugin, nada muda e o KWin segue com o desfoque comum.
for f in /usr/lib/*/qt6/plugins/kwin/effects/plugins/better_blur_dx.so; do
  [ -e "$f" ] || continue
  case ":${XDG_CONFIG_DIRS:-/etc/xdg}:" in
    *:/usr/share/alpendre/kwin-vidro:*) ;;
    *) XDG_CONFIG_DIRS="/usr/share/alpendre/kwin-vidro:${XDG_CONFIG_DIRS:-/etc/xdg}"; export XDG_CONFIG_DIRS ;;
  esac
done
