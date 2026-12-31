# Alpendre OS: componentes

As peças do Alpendre OS que não dependem da distribuição de base: servem ao Alpendre OS base Ubuntu
(26.04 em diante) e ao Alpendre OS base Debian (testing). Cada distribuição só instala os
pacotes daqui pelo repositório APT único do Alpendre, o [alpendre-os-apt](https://github.com/1tbps/alpendre-os-apt)
(https://1tbps.github.io/alpendre-os-apt/), que tem uma pasta por distribuição:

```
pool/comum/      pacotes que servem a todas (Digitação, tema, etiqueta...): uma vez só
pool/<suíte>/    só daquela distribuição (alpendre-release, alpendre-kwin-*)
dists/<suíte>/   índice assinado de cada distribuição = comum + a pasta dela
```

| Caminho | O que é |
|---|---|
| `packages/alpendre-digitacao` | Alpendre Digitação, curso de digitação (Python + Qt 6) |
| `packages/alpendre-etiqueta` | etiqueta do computador no papel de parede (Patrimônio, IP, domínio...) |
| `packages/alpendre-corporativo` | Entrar no domínio (Active Directory) e Pasta do scanner |
| `packages/alpendre-papeis-de-parede` | papéis de parede |
| `packages/alpendre-plymouth` | tela de inicialização |
| `packages/alpendre-grub-tema` | menu do GRUB (gerado por `arte/gerar-grub.py`): tema no menu do pendrive; no sistema instalado, menu em texto, que só aparece com dual boot |
| `packages/alpendre-kde-tema` | Alpendre Claro e Alpendre Escuro, tela de login, avatares (30 desenhos de `arte/gerar-avatares.py`, no lugar dos do KDE; a conta nova sem foto ganha um sorteado), padrões do KWin e teclado (ç no Brave, no Chrome e nos apps feitos com ele, último layout usado); o Firefox, ao virar o navegador padrão, usa o atalho do sistema, com ícone; nos HDs mecânicos, fila BFQ do disco (programas abrem mais rápido com o disco ocupado) e programas principais lidos para a memória depois do login; entra com a sessão limpa, sem reabrir os programas da última vez |
| `packages/alpendre-cinnamon-tema` | Alpendre Claro e Alpendre Escuro no Cinnamon (Mint), botão do menu, tela de login e lista de papéis de parede |
| `packages/alpendre-kwin-cantos`, `packages/alpendre-kwin-botoes`, `packages/alpendre-kwin-vidro` | cantos arredondados, botões redondos e vidro do painel e dos menus (compilados por distribuição) |
| `packages/alpendre-estilo-aplicativo` | estilo de aplicativo do KDE (botões, abas, caixas de marcar) em 3 visuais: Vidro (padrão), Porta e Arco; segue as cores e a cor de destaque do KDE; tira Breeze, Fusion e MS Windows 9x da lista, sem desinstalar (compilado por distribuição, junto com os `alpendre-kwin-*`) |
| `packages/alpendre-cursores` | cursores próprios: Madeira, Tesouro, Sóbrio (Claro e Escuro, os padrões) e Gelatina em 8 cores (gerados por `arte/gerar-cursores.py`) |
| `packages/alpendre-icones` | pastas e programas do sistema (Dolphin, Discover, Konsole, Configurações), lixeira, computador e documentos do Office em 4 estilos: Porta (padrão), Porta Suave, Telhado e Arco; no KDE, nas duas Portas e no Arco, as pastas, a lixeira, o computador, o Discover e as Configurações seguem a cor de destaque, e a porta do menu acompanha o tema (geradas por `arte/gerar-icones.py`, que também desenha os ícones do menu, das Configurações e dos botões do KDE no `alpendre-kde-tema`) |
| `packages/alpendre-sem-breeze` | ocupa o lugar do `breeze-icon-theme`, que o KDE exige, para o tema de ícones Breeze sair sem levar o KDE; traz só os ícones da bandeja e os que completam os nossos. Instalar uma vez em cada computador com KDE (`sudo apt install alpendre-sem-breeze`); para voltar, `sudo apt install breeze-icon-theme` |
| `packages/alpendre-oh-my-bash` | Oh My Bash no terminal dos usuários novos |
| `packages/alpendre-teclado` | ª e º no teclado EUA internacional (Alt da direita + 9 e + 0), refeito a cada atualização do xkb-data |
| `windows/etiqueta-windows` | a mesma etiqueta para Windows 10 e 11 (não é pacote .deb) |
| `arte/` | fontes da arte: ilustrações originais, logo vetorial, gerador |
| `destinos/` | uma configuração por distribuição que recebe os pacotes |

O que é de cada distribuição (identificação `alpendre-release`, instalador, lista de pacotes, montagem
da ISO) fica no repositório dela, como o [alpendre-os-ubuntu](https://github.com/1tbps/alpendre-os-ubuntu).

## Mandar uma mudança para as máquinas

1. Mude os arquivos em `packages/<pacote>`.
2. **Suba a versão**: `scripts/subir-versao.sh <pacote>` (vira a data de hoje, ex. `2026.12.11`).
   O Alpendre Digitação tem versão própria: entrada nova em `packages/alpendre-digitacao/debian/changelog`.
   Sem versão nova, a mudança não sai: versão já publicada não é trocada.
3. Envie para o GitHub e rode **Actions > Publicar componentes > Run workflow**. Os pacotes vão para
   o alpendre-os-apt, para todas as distribuições de `destinos/`; as máquinas recebem pelo Discover, e a
   próxima ISO já sai com eles.

Os `alpendre-kwin-*` são compilados de novo a cada publicação no container de cada distribuição, e a
versão leva a do KWin com a revisão da distribuição (`2026.12.11+kwin6.7.4-3`): quando a distribuição atualizar o Plasma, é só
publicar de novo.

**SourceForge**: `scripts/enviar-sourceforge.sh` envia as ISOs; é usado pelo "Montar ISO" das quatro versões quando a opção é marcada.

**Sem o GitHub** (com a chave no computador): `scripts/empacotar.sh /tmp/debs` e
`scripts/apt-publicar.sh destinos/ubuntu-26.10.env /tmp/debs`.

## Nova distribuição

Crie `destinos/<nome>.env` (copie o do Ubuntu e troque nome, imagem, suíte, versão e os nomes dos
pacotes de compilação do KWin) e acrescente-o às duas listas "destino" do
`.github/workflows/publicar.yml`. A suíte (codinome da distribuição) é o nome da pasta dela no
alpendre-os-apt e precisa ser diferente das outras. O alpendre-release dela é publicado com
`apt-publicar.sh <destino> <pasta> --da-distribuicao`.

Distribuição sem KDE (como o Alpendre Pop, `destinos/pop-26.04.env`, COSMIC, e o Alpendre Mint, `destinos/mint-27.env`, Cinnamon): não vai para as listas
"destino" do workflow, porque não recebe os alpendre-kwin-*. Ela recebe os pacotes comuns do mesmo
jeito: a cada publicação, o índice de toda distribuição que já tem algo no alpendre-os-apt é refeito.

## Segredos do GitHub (Settings > Secrets and variables > Actions)

- `ALPENDRE_APT_CHAVE`: chave gpg que assina o alpendre-os-apt (`4B8B 9152 8E2E 63E6 027C  F5A8 4DF7 3674 A5A6 FC00`,
  a mesma do alpendre-os-ubuntu; cópia no Bitwarden).
- `ALPENDRE_APT_DEPLOY_KEY`: chave SSH com escrita no `alpendre-os-apt` (deploy key). Os dois segredos ficam
  também no repositório de cada distribuição, que publica o alpendre-release dela.

## Licença

Alpendre OS Project, 2026. O que foi feito para o Alpendre OS neste repositório é software livre, sob a
[GNU GPL versão 3](LICENSE) ou, se preferir, qualquer versão posterior: qualquer pessoa pode usar,
estudar, modificar e distribuir; quem distribuir uma versão modificada mantém o código aberto.

As partes que têm licença própria continuam com ela (veja o `LICENSE` ou o `copyright` da pasta de cada
uma), como os `alpendre-kwin-*`, o Oh My Bash, os ícones do Breeze, os sons e as músicas da Digitação (CC0;
créditos em `packages/alpendre-digitacao/data/sons/LEIA-ME`).
