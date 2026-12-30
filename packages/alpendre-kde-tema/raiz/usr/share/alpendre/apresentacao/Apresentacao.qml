// Alpendre OS: tela de apresentação do KDE (depois da senha), igual à tela de inicialização
// (pacote alpendre-plymouth): fundo preto, o logo do fabricante do computador no centro e o nome
// Alpendre OS embaixo, com o brilho. Posições e tempos são os do alpendre.plymouth.
// Os temas Alpendre Claro e Escuro usam este arquivo no contents/splash/Splash.qml.
// Imagens geradas por arte/gerar-plymouth.py.
import QtQuick
import QtQuick.Window
import org.kde.kirigami as Kirigami

Rectangle {
    id: tela
    color: "black"

    property int stage   // o ksplashqml avisa aqui cada etapa do carregamento; no fim ele mesmo fecha a tela

    Item {
        id: conteudo
        anchors.fill: parent
        opacity: 0
        OpacityAnimator on opacity { from: 0; to: 1; duration: 300 }

        // logo que a placa-mãe guarda (tabela BGRT do UEFI), no tamanho real, em pixels da tela
        Image {
            id: fabricante
            visible: status === Image.Ready
            source: "file:///sys/firmware/acpi/bgrt/image"
            width: sourceSize.width / Screen.devicePixelRatio
            height: sourceSize.height / Screen.devicePixelRatio
            x: Math.round((tela.width - width) / 2)
            y: Math.round(tela.height * 0.382 - height / 2)
        }

        // sem logo do fabricante (máquina virtual, PC montado): a porta do Alpendre
        Image {
            visible: fabricante.status === Image.Error
            source: "porta.png"
            x: Math.round((tela.width - width) / 2)
            y: Math.round(tela.height * 0.382 - height / 2)
        }

        // o nome: 24 quadros com o brilho passando (1 s) e o nome parado (1 s),
        // numa tira com um quadro de 64 px a cada 70
        Item {
            readonly property int parado: 24
            property real tempo: parado
            width: brilho.width
            height: 64
            clip: true
            x: Math.round((tela.width - width) / 2)
            y: Math.round(tela.height * 0.78 - height / 2)

            Image {
                id: brilho
                source: "nome-brilho.png"
                y: -70 * Math.min(parent.parado, Math.floor(parent.tempo))
            }

            NumberAnimation on tempo {
                from: 0; to: 48
                duration: 2000
                loops: Animation.Infinite
                running: Kirigami.Units.longDuration > 1   // parado para quem desligou as animações
            }
        }
    }
}
