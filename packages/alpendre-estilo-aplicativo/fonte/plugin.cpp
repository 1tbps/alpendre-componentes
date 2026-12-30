#include "estilo.h"
#include <QStylePlugin>

class AlpendreEstiloPlugin : public QStylePlugin
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID QStyleFactoryInterface_iid FILE "alpendre.json")
public:
    QStyle *create(const QString &chave) override
    {
        if (chave.compare(QLatin1String("Alpendre-Porta"), Qt::CaseInsensitive) == 0)
            return new AlpendreEstilo;
        return nullptr;
    }
};

#include "plugin.moc"
