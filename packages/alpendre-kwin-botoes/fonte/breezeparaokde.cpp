// SPDX-License-Identifier: GPL-2.0-or-later
// Alpendre OS. A tela "Botões da barra de título" das Configurações pede a decoração org.kde.breeze pelo
// nome, e só a acha entre os arquivos .so. Este arquivo ocupa esse nome (org.kde.breeze.so) e passa cada
// pedido ao Breeze de verdade, guardado ao lado sem o final .so (DEBIAN/preinst). Ele se declara um motor de
// temas sem lista de temas, e por isso não aparece em Decorações da janela.
#include <KDecoration3/Decoration>
#include <KDecoration3/DecorationButton>
#include <KDecoration3/DecorationThemeProvider>
#include <KPluginFactory>

#include <QPluginLoader>

class SemTemas : public KDecoration3::DecorationThemeProvider
{
    Q_OBJECT
public:
    explicit SemTemas(QObject *parent)
        : KDecoration3::DecorationThemeProvider(parent)
    {
    }
    QList<KDecoration3::DecorationThemeMetaData> themes() const override
    {
        return {};
    }
};

class BreezeParaOKde : public KPluginFactory
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID KPluginFactory_iid FILE "breezeparaokde.json")
    Q_INTERFACES(KPluginFactory)

protected:
    QObject *create(const char *iface, QWidget *, QObject *parent, const QVariantList &args) override
    {
        const auto pede = [iface](const QMetaObject &classe) {
            return qstrcmp(iface, classe.className()) == 0;
        };
        if (pede(KDecoration3::DecorationThemeProvider::staticMetaObject)) {
            return new SemTemas(parent);
        }
        auto breeze = qobject_cast<KPluginFactory *>(QPluginLoader(QStringLiteral(BREEZE_GUARDADO)).instance());
        if (!breeze) {
            return nullptr;
        }
        if (pede(KDecoration3::DecorationButton::staticMetaObject)) {
            return breeze->create<KDecoration3::DecorationButton>(parent, args);
        }
        if (pede(KDecoration3::Decoration::staticMetaObject)) {
            return breeze->create<KDecoration3::Decoration>(parent, args);
        }
        return nullptr;
    }
};

#include "breezeparaokde.moc"
