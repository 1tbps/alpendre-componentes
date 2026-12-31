# Alpendre OS (KDE): categorias do menu com ícones coloridos (cópias em /usr/share/alpendre/kde-menu)
case ":${XDG_DATA_DIRS:-/usr/local/share:/usr/share}:" in
  *:/usr/share/alpendre/kde-menu:*) ;;
  *) XDG_DATA_DIRS="/usr/share/alpendre/kde-menu:${XDG_DATA_DIRS:-/usr/local/share:/usr/share}"; export XDG_DATA_DIRS ;;
esac
# Quem já usava o Alpendre Claro antes do vidro (29/12/2026) tem o estilo escuro gravado nos padrões do
# tema, e as letras escuras sumiriam nele: passa para o estilo claro. Não mexe na escolha da pessoa.
alpendre_kdd="${XDG_CONFIG_HOME:-$HOME/.config}/kdedefaults"
if grep -qsx org.alpendre.claro.desktop "$alpendre_kdd/package" && grep -qsx name=alpendre "$alpendre_kdd/plasmarc"; then
  sed -i 's/^name=alpendre$/name=alpendre-claro/' "$alpendre_kdd/plasmarc"
fi
# Até 29/12/2026 o Alpendre não tinha tela de apresentação: tira o "nenhuma" gravado nos padrões do tema e
# o Breeze, que não existe mais nessa lista. Quem escolher "Nenhum" nas Configurações continua sem ela.
sed -i '/^Theme=None$/d' "$alpendre_kdd/ksplashrc" 2>/dev/null || true
sed -i '/^Theme=org\.kde\.breeze.*$/d' "$alpendre_kdd/ksplashrc" "$alpendre_kdd/../ksplashrc" 2>/dev/null || true
# Até 30/12/2026 o estilo de aplicativo dos temas era o Breeze; agora é o Alpendre Vidro. Troca só o padrão
# gravado pelo tema: o estilo que a pessoa escolheu fica no kdeglobals dela, que não é tocado.
if grep -qs '^org\.alpendre\.' "$alpendre_kdd/package" && [ -f /usr/share/kstyle/themes/alpendre-vidro.themerc ]; then
  sed -i 's/^widgetStyle=[Bb]reeze$/widgetStyle=Alpendre-Vidro/' "$alpendre_kdd/kdeglobals" 2>/dev/null || true
fi
# Até 30/12/2026 os cursores eram Porta, Telhado e Arco, que saíram do alpendre-cursores: quem usava um deles
# passa para o Sóbrio do seu tema (Escuro no claro, Claro no escuro). Outros cursores não são tocados.
alpendre_cur=Escuro; grep -qsx org.alpendre.escuro.desktop "$alpendre_kdd/package" && alpendre_cur=Claro
sed -i -E "s/^cursorTheme=Alpendre-Cursores-(Porta|Telhado|Arco)-.*$/cursorTheme=Alpendre-Cursores-Sobrio-$alpendre_cur/" "$alpendre_kdd/kcminputrc" "$alpendre_kdd/../kcminputrc" 2>/dev/null || true
unset alpendre_kdd alpendre_cur
