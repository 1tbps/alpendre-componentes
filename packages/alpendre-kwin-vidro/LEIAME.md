# alpendre-kwin-vidro

Efeito do KWin "Better Blur DX" (de Xarblu, taj_ny e colaboradores, GPL-3.0): desfoque leve atrás do
painel e dos menus, com a imagem se curvando nas bordas, como vidro.

- `fonte/`: cópia do projeto original, versão 2.6.0 (commit `811bce8`). Ficaram de fora só os
  arquivos do Nix, do GitHub e as ferramentas de teste. Uma mudança nossa, em `src/blur.cpp` e `src/blur.h`
  (comentários "Alpendre:"): o brilho (`Brightness`) só vale quando as cores do sistema são escuras.
- `raiz/`: os padrões do Alpendre (`/usr/share/alpendre/kwin-vidro/kwinrc`) e o script de início da sessão
  que os põe na frente dos do `/etc/xdg`. Sem o pacote, o KWin segue com o desfoque comum.
- Compilado por `scripts/compilar-kwin.sh` no container de cada distribuição, contra o KWin dela.
  **Precisa ser recompilado a cada versão nova do Plasma**, como os cantos e os botões.
- O desenho de vidro (fundo, brilho e borda) fica no estilo do Plasma do pacote alpendre-kde-tema.
- Dá-se mal com o efeito "Janelas gelatinosas".
- Origem: https://github.com/xarblu/kwin-effects-better-blur-dx
