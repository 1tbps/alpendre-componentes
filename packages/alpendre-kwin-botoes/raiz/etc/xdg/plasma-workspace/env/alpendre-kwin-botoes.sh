# Alpendre OS (KDE): a decoração das janelas "Sierra Breeze Enhanced" passou a se chamar "Alpendre"
# (30/12/2026). Quem já a usava tem o nome antigo gravado; sem a troca, as janelas seguiriam iguais, mas as
# Configurações não mostrariam nenhuma decoração marcada. Não mexe em quem usa outra.
for alpendre_rc in "${XDG_CONFIG_HOME:-$HOME/.config}/kwinrc" "${XDG_CONFIG_HOME:-$HOME/.config}/kdedefaults/kwinrc"; do
  if grep -qsx 'theme=Sierra Breeze Enhanced' "$alpendre_rc"; then
    sed -i --follow-symlinks 's/^theme=Sierra Breeze Enhanced$/theme=Alpendre/' "$alpendre_rc"
  fi
done
unset alpendre_rc
# Programas GTK (Firefox): na primeira entrada de um usuário novo, o KDE só desenha para eles os botões da
# nossa decoração se o tema GTK já estiver gravado, e quem grava (gtk_theme, do kde-config-gtk-style) roda
# depois; ficavam os botões do Breeze. Aqui o mesmo programa do KDE roda antes.
if [ ! -e "${XDG_CONFIG_HOME:-$HOME/.config}/gtk-3.0/settings.ini" ] && [ -x /usr/lib/x86_64-linux-gnu/kconf_update_bin/gtk_theme ]; then
  timeout 5 /usr/lib/x86_64-linux-gnu/kconf_update_bin/gtk_theme >/dev/null 2>&1 || true
fi
