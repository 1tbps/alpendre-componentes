#include "estilo.h"
#include <QStylePlugin>

class AlpendreEstiloPlugin : public QStylePlugin
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID QStyleFactoryInterface_iid FILE "alpendre.json")
public:
    QStyle *create(const QString &chave) override
    {
        using V = AlpendreEstilo::Visual;
        const std::pair<QLatin1String, V> visuais[] = {{QLatin1String("Alpendre-Porta"), V::Porta},
                                                       {QLatin1String("Alpendre-Arco"), V::Arco},
                                                       {QLatin1String("Alpendre-Vidro"), V::Vidro}};
        for (const auto &[nome, visual] : visuais)
            if (chave.compare(nome, Qt::CaseInsensitive) == 0)
                return new AlpendreEstilo(visual);
        return nullptr;
    }
};

#include "plugin.moc"
