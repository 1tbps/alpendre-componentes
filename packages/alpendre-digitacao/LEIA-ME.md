# Alpendre Digitação

Curso de digitação em português do Alpendre OS (Python + PyQt6, no visual do KDE Plasma).

- Rodar do código-fonte: `python3 -m alpendre_digitacao`
- Testes da lógica: `python3 -m unittest discover -s testes`
- Capturas de tela sem abrir janela (claro e escuro): `python3 ferramentas/capturas.py /tmp/capturas`
  (opcional: `claro,escuro:#e95420` para testar outra cor de destaque)
- Conta Google: o cadastro do programa (JSON do cliente "App para computador", do Google Cloud) é lido de
  `~/.config/alpendre-digitacao/google.json`, de `data/google.json` (entra no pacote; não vai para o Git) ou de
  `/usr/share/alpendre-digitacao/google.json`. Sem ele, a seção não aparece em Configurações.

Organização:
- `alpendre_digitacao/` lógica sem interface (teclado, lições, motor, progresso, jogos, sons)
- `alpendre_digitacao/ui/` telas em Qt; cores sempre lidas da paleta do KDE (`ui/estilo.py`)
- `data/` atalho, ícone, sons e músicas (créditos em `data/sons/LEIA-ME`)
- `data/atleta/` os quadros do atleta da corrida: 60 quadros (dois passos) a partir do desenho do Fernando
  (`ferramentas/atleta-folha.jpg`). Gerados por `ferramentas/desenhar-atleta.py` (instruções no próprio arquivo).
  A cor da roupa vem da cor de destaque do KDE.
- `sons/` os programas que geram os sons: `gerar-teclas.py` (teclas e espaço), `gerar-sons.py` (os demais e a música
  do jogo) e `converter-musicas.py` (músicas das lições)

A versão anterior (GTK4, Alpendre Debian) está guardada no primeiro commit deste repositório (204ccf5, "Alpendre Digitação 0.3.0 (GTK4) como referência") e no repositório alpendre-os (packages/alpendre-digitacao).
