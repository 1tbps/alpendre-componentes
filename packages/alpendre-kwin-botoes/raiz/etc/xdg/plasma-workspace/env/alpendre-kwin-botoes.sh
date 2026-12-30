# Alpendre OS (KDE): a decoração das janelas "Sierra Breeze Enhanced" passou a se chamar "Alpendre"
# (30/12/2026). Quem já a usava tem o nome antigo gravado; sem a troca, as janelas seguiriam iguais, mas as
# Configurações não mostrariam nenhuma decoração marcada. Não mexe em quem usa outra.
for alpendre_rc in "${XDG_CONFIG_HOME:-$HOME/.config}/kwinrc" "${XDG_CONFIG_HOME:-$HOME/.config}/kdedefaults/kwinrc"; do
  if grep -qsx 'theme=Sierra Breeze Enhanced' "$alpendre_rc"; then
    sed -i --follow-symlinks 's/^theme=Sierra Breeze Enhanced$/theme=Alpendre/' "$alpendre_rc"
  fi
done
unset alpendre_rc
