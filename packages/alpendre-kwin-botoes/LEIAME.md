# alpendre-kwin-botoes

Decoração de janelas "Sierra Breeze Enhanced" (de kupiqu e colaboradores, GPL-2.0+, baseada
no Breeze): botões redondos no estilo do macOS (fechar, minimizar, maximizar) e segue o
esquema de cores (Alpendre Claro / Alpendre Escuro).

- `fonte/`: cópia do projeto original, commit `4a4f085`. Mudanças: o nome que aparece nas
  Configurações é "Alpendre" (nos dois .json; os arquivos seguem com o nome original) e o `breezeparaokde`.
- Compilada por `scripts/compilar-kwin.sh` no container de cada distribuição, contra o KWin
  dela. Se não compilar, a distribuição fica com a decoração Breeze (o KWin volta sozinho para ela).
- O KWin procura a decoração pelo nome do arquivo: `library=sierrabreezeenhanced`. O pacote leva também um
  link com o nome antigo (`org.kde.sierrabreezeenhanced.so`), para quem entrou no sistema antes de 24/12/2026.
- Quem já usava a decoração tem o nome antigo gravado: `raiz/etc/xdg/plasma-workspace/env/alpendre-kwin-botoes.sh`
  troca na entrada da sessão.
- O Breeze sai da lista, mas fica instalado como reserva (`DEBIAN/preinst`): o KWin volta para ele se a nossa
  não abrir. No lugar dele fica o `fonte/breezeparaokde.cpp`, porque a tela "Botões da barra de título" pede o
  Breeze pelo nome e sem ele fica sem desenhos. Removendo este pacote, ele volta para a lista.
- Padrões do Alpendre em `/etc/xdg/sierrabreezeenhancedrc` (pacote alpendre-kde-tema).
- Origem: https://github.com/kupiqu/SierraBreezeEnhanced
