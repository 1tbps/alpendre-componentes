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
unset alpendre_kdd
