#!/bin/bash
# Envia arquivos ao SourceForge (https://sourceforge.net/projects/alpendre-os/files/).
# Usado pelo "Montar ISO" das quatro versões, só quando a pessoa marca a opção.
#
#   enviar-sourceforge.sh testar                       entra e lista a pasta do projeto; não envia nada
#   enviar-sourceforge.sh enviar PASTA ARQUIVO...      ex.: enviar Ubuntu/26.10.2 x.iso x.iso.sha256
#
# A metade privada da chave SSH vem na variável SOURCEFORGE_CHAVE (segredo do GitHub). Nada é apagado lá.
set -euo pipefail
SERVIDOR=${SF_SERVIDOR:-frs.sourceforge.net}; PORTA=${SF_PORTA:-22}; USUARIO=${SF_USUARIO:-silliconv8}
DESTINO=${SF_DESTINO:-/home/frs/project/alpendre-os}
# Publicada em https://sourceforge.net/p/forge/documentation/SSH%20Key%20Fingerprints/ (conferida em 30/12/2026)
IMPRESSAO=${SF_IMPRESSAO:-SHA256:209BDmH3jsRyO9UeGPPgLWPSegKmYCBIya0nR/AWWCY}
erro() { echo "ERRO: $*" >&2; exit 1; }

acao=${1:-}; [ $# -gt 0 ] && shift
case "$acao" in
  testar) ;;
  enviar) [ $# -ge 2 ] || erro "faltou a pasta ou o arquivo"
          pasta=$1; shift
          [[ $pasta =~ ^[A-Za-z0-9][A-Za-z0-9._-]*(/[A-Za-z0-9][A-Za-z0-9._-]*)*$ ]] || erro "pasta inválida: $pasta"
          for a; do [ -s "$a" ] || erro "arquivo não existe ou está vazio: $a"; done ;;
  *) sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'; exit 1 ;;
esac
[ -n "${SOURCEFORGE_CHAVE:-}" ] || erro "falta o segredo SOURCEFORGE_CHAVE neste repositório"

T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
(umask 077; printf '%s\n' "$SOURCEFORGE_CHAVE" > "$T/chave"); unset SOURCEFORGE_CHAVE
# o servidor só é aceito se for mesmo o do SourceForge
ssh-keyscan -T 20 -p "$PORTA" -t ed25519 "$SERVIDOR" > "$T/servidor" 2>/dev/null || true
veio=$(ssh-keygen -lf "$T/servidor" 2>/dev/null | awk '{ print $2 }')
[ "$veio" = "$IMPRESSAO" ] || erro "a identidade de $SERVIDOR não confere: veio [$veio], esperado [$IMPRESSAO]"
OPCOES=(-i "$T/chave" -o IdentitiesOnly=yes -o BatchMode=yes -o StrictHostKeyChecking=yes -o "UserKnownHostsFile=$T/servidor"
        -o ConnectTimeout=30 -o ServerAliveInterval=30)

if [ "$acao" = testar ]; then
  echo "ls -l $DESTINO" | sftp -b - -P "$PORTA" "${OPCOES[@]}" "$USUARIO@$SERVIDOR"
  echo "Acesso ao SourceForge funcionando."
  exit 0
fi

# monta a árvore da pasta com atalhos: o rsync cria as pastas que faltam lá e envia os arquivos inteiros
mkdir -p "$T/envio/$pasta"
for a; do ln -s "$(realpath "$a")" "$T/envio/$pasta/$(basename "$a")"; done
for tentativa in 1 2 3 4; do
  # -P continua de onde parou se a conexão cair
  if rsync -rtLP --no-inc-recursive -e "ssh -p $PORTA ${OPCOES[*]}" "$T/envio/" "$USUARIO@$SERVIDOR:$DESTINO/"; then
    echo "Enviado: https://sourceforge.net/projects/alpendre-os/files/$pasta/"
    exit 0
  fi
  [ "$tentativa" = 4 ] || { echo "Tentativa $tentativa falhou; de novo em $((tentativa * 30)) s" >&2; sleep "${SF_ESPERA:-$((tentativa * 30))}"; }
done
erro "o envio falhou 4 vezes"
