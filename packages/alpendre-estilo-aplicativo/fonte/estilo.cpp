#include "estilo.h"
#include <KWindowEffects>
#include <KX11Extras>
#include <QAbstractItemView>
#include <QDialog>
#include <QGuiApplication>
#include <QMainWindow>
#include <QPaintEvent>
#include <QPainter>
#include <QPainterPath>
#include <QStyleFactory>
#include <QStyleOption>
#include <QTimer>
#include <QWindow>
#include <algorithm>
#include <cmath>

namespace
{
using V = AlpendreEstilo::Visual;
constexpr qreal RAIO_ABA = 14;
constexpr int LARGURA_MAIS_MENOS = 26;
constexpr int CHAVINHA = 32;  // largura da caixa de marcar do Arco
constexpr int CAIXA_ARCO = CHAVINHA + 2;
constexpr int FOLGA_ABA = 6;  // espaço entre a aba solta (Arco e Vidro) e o quadro

// Fundo das janelas no Vidro: quanto da cor da janela fica por cima do desfoque. As listas somam metade disso.
constexpr qreal VIDRO_JANELA = 0.70;
constexpr qreal VIDRO_LISTA = 0.35;
constexpr int RAIO_JANELA = 16;  // o Size do alpendre-kwin-cantos no kwinrc
constexpr char JANELA_DE_VIDRO[] = "_alpendre_vidro";
constexpr char LISTA_DE_VIDRO[] = "_alpendre_vidro_lista";

qreal raioPeca(V v, const QRectF &r)
{
    const qreal meio = qMin(r.width(), r.height()) / 2;
    return qMin(meio, v == V::Porta ? 8.0 : v == V::Arco ? 17.0 : 11.0);
}
qreal raioQuadro(V v) { return v == V::Porta ? 12 : v == V::Arco ? 18 : 14; }

// Sem o Breeze, cair no Fusion: sem base definida o Qt pediria este mesmo estilo de novo, sem fim.
QString base()
{
    return QStyleFactory::keys().contains(QLatin1String("breeze"), Qt::CaseInsensitive) ? QStringLiteral("breeze")
                                                                                       : QStringLiteral("fusion");
}

QColor misturar(const QColor &a, const QColor &b, qreal t)
{
    return QColor::fromRgbF(a.redF() + (b.redF() - a.redF()) * t, a.greenF() + (b.greenF() - a.greenF()) * t,
                            a.blueF() + (b.blueF() - a.blueF()) * t);
}

qreal luz(const QColor &c)
{
    const auto f = [](qreal v) { return v <= 0.04045 ? v / 12.92 : std::pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.redF()) + 0.7152 * f(c.greenF()) + 0.0722 * f(c.blueF());
}

// Texto claro ou escuro por cima da cor de destaque, que é o usuário quem escolhe
QColor sobre(const QColor &fundo)
{
    return luz(fundo) > 0.36 ? QColor(0x23, 0x26, 0x29) : QColor(Qt::white);
}

struct Tintas {
    QColor janela, texto, destaque;
    bool ligado, mouse, apertado;
    explicit Tintas(const QStyleOption *o)
        : janela(o->palette.color(QPalette::Window)), texto(o->palette.color(QPalette::WindowText)),
          destaque(o->palette.color(QPalette::Active, QPalette::Highlight)), ligado(o->state & QStyle::State_Enabled),
          mouse(ligado && (o->state & QStyle::State_MouseOver)), apertado(ligado && (o->state & QStyle::State_Sunken))
    {
    }
    QColor peca(qreal forca = 0.14) const
    {
        return misturar(janela, texto, forca + (apertado ? 0.14 : mouse ? 0.07 : 0));
    }
    // no tema claro o vidro é branco, e não cinza
    QColor vidroVazio(qreal forca) const
    {
        return luz(janela) > 0.4 ? misturar(Qt::white, texto, apertado ? 0.18 : mouse ? 0.08 : 0.02) : peca(forca);
    }
    QColor acento() const
    {
        return misturar(destaque, apertado ? QColor(Qt::black) : QColor(Qt::white), apertado ? 0.18 : mouse ? 0.12 : 0);
    }
    QColor linha() const { return misturar(janela, texto, 0.22); }
};

struct Pincel {
    QPainter *p;
    Pincel(QPainter *pintor, bool ligado) : p(pintor)
    {
        p->save();
        p->setRenderHint(QPainter::Antialiasing);
        p->setPen(Qt::NoPen);
        if (!ligado)
            p->setOpacity(p->opacity() * 0.45);
    }
    ~Pincel() { p->restore(); }
};

// Retângulo com um raio em cada canto: cima-esquerda, cima-direita, baixo-direita, baixo-esquerda
QPainterPath forma(const QRectF &r, qreal ce, qreal cd, qreal bd, qreal be)
{
    QPainterPath c;
    c.moveTo(r.left() + ce, r.top());
    c.lineTo(r.right() - cd, r.top());
    c.arcTo(QRectF(r.right() - 2 * cd, r.top(), 2 * cd, 2 * cd), 90, -90);
    c.lineTo(r.right(), r.bottom() - bd);
    c.arcTo(QRectF(r.right() - 2 * bd, r.bottom() - 2 * bd, 2 * bd, 2 * bd), 0, -90);
    c.lineTo(r.left() + be, r.bottom());
    c.arcTo(QRectF(r.left(), r.bottom() - 2 * be, 2 * be, 2 * be), 270, -90);
    c.lineTo(r.left(), r.top() + ce);
    c.arcTo(QRectF(r.left(), r.top(), 2 * ce, 2 * ce), 180, -90);
    c.closeSubpath();
    return c;
}

QPainterPath porta(const QRectF &r)
{
    return forma(r, r.width() * 0.46, r.width() * 0.46, r.width() * 0.16, r.width() * 0.16);
}

QRectF centro(const QRect &r, qreal l, qreal a)
{
    return QRectF(r.x() + (r.width() - l) / 2.0, r.y() + (r.height() - a) / 2.0, l, a);
}

bool focoTeclado(const QStyleOption *o)
{
    return (o->state & QStyle::State_HasFocus) && (o->state & QStyle::State_KeyboardFocusChange);
}

void contorno(QPainter *p, const QRectF &r, qreal raio, const QColor &cor, qreal esp)
{
    p->setBrush(Qt::NoBrush);
    p->setPen(QPen(cor, esp));
    p->drawRoundedRect(r.adjusted(esp / 2, esp / 2, -esp / 2, -esp / 2), raio - esp / 2, raio - esp / 2);
}

void seta(QPainter *p, const QRect &r, const QColor &cor)
{
    const QPointF c = QRectF(r).center();
    p->setBrush(Qt::NoBrush);
    p->setPen(QPen(cor, 1.6, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
    p->drawPolyline(QPolygonF{c + QPointF(-4, -2), c + QPointF(0, 2), c + QPointF(4, -2)});
}

// Vidro: tinta com um reflexo em cima, um clarão embaixo e a borda clara
void vidro(QPainter *p, const QPainterPath &c, const QColor &tinta, const Tintas &t, bool colorido)
{
    const QRectF r = c.boundingRect();
    const bool claro = luz(t.janela) > 0.4;
    p->setPen(Qt::NoPen);
    p->setBrush(tinta);
    p->drawPath(c);
    const auto branco = [](qreal a) { return QColor::fromRgbF(1, 1, 1, a); };
    const qreal f = colorido ? 0.24 : claro ? 0.75 : 0.13;
    QLinearGradient g(r.topLeft(), r.bottomLeft());
    g.setColorAt(0, branco(f));
    g.setColorAt(0.55, branco(0));
    g.setColorAt(1, branco(f * 0.45));
    p->setBrush(g);
    p->drawPath(c);
    QLinearGradient b(r.topLeft(), r.bottomLeft());
    if (claro && !colorido) {
        b.setColorAt(0, misturar(t.janela, t.texto, 0.16));
        b.setColorAt(1, misturar(t.janela, t.texto, 0.34));
    } else {
        b.setColorAt(0, branco(colorido ? 0.6 : 0.42));
        b.setColorAt(0.5, branco(0.16));
        b.setColorAt(1, branco(0.2));
    }
    p->save();
    p->setClipPath(c, Qt::IntersectClip);
    p->setBrush(Qt::NoBrush);
    p->setPen(QPen(QBrush(b), 2)); // metade cai fora do recorte: sobra 1 ponto
    p->drawPath(c);
    p->restore();
}

QPainterPath redondo(const QRectF &r, qreal raio)
{
    QPainterPath c;
    c.addRoundedRect(r, raio, raio);
    return c;
}

void campo(V v, QPainter *p, const QStyleOption *o)
{
    const Tintas t(o);
    Pincel x(p, t.ligado);
    const QRectF r(o->rect);
    const qreal raio = raioPeca(v, r);
    p->setBrush(o->palette.color(QPalette::Base));
    p->drawRoundedRect(r, raio, raio);
    if (v == V::Vidro) { // sombra de dentro, como um rebaixo no vidro
        QLinearGradient g(r.topLeft(), r.topLeft() + QPointF(0, 4));
        g.setColorAt(0, QColor(0, 0, 0, 40));
        g.setColorAt(1, QColor(0, 0, 0, 0));
        p->setBrush(g);
        p->drawRoundedRect(r, raio, raio);
    }
    const bool foco = t.ligado && (o->state & QStyle::State_HasFocus);
    contorno(p, r, raio, foco ? t.destaque : t.mouse ? misturar(t.linha(), t.destaque, 0.6) : t.linha(), foco ? 2 : 1);
}

void botao(V v, QPainter *p, const QStyleOption *o, bool cheio, bool plano)
{
    const Tintas t(o);
    Pincel x(p, t.ligado);
    const QRectF r(o->rect);
    const qreal raio = raioPeca(v, r);
    if (cheio || !plano || t.mouse || t.apertado) {
        if (v == V::Vidro) {
            vidro(p, redondo(r, raio), cheio ? t.acento() : t.vidroVazio(0.1), t, cheio);
        } else {
            p->setBrush(cheio ? t.acento() : t.peca(v == V::Arco ? 0.04 : 0.14));
            p->drawRoundedRect(r, raio, raio);
            if (v == V::Arco && !cheio)
                contorno(p, r, raio, t.mouse ? misturar(t.linha(), t.destaque, 0.6) : t.linha(), 1.5);
        }
    }
    if (focoTeclado(o))
        contorno(p, r, raio, cheio ? sobre(t.destaque) : t.destaque, 2);
}

bool botaoCheio(const QStyleOption *o)
{
    if (o->state & QStyle::State_On)
        return true;
    const auto *b = qstyleoption_cast<const QStyleOptionButton *>(o);
    return b && (b->features & QStyleOptionButton::DefaultButton) && (o->state & QStyle::State_Enabled);
}

void marca(V v, QPainter *p, const QStyleOption *o, bool redonda)
{
    const Tintas t(o);
    Pincel x(p, t.ligado);
    const bool meio = o->state & QStyle::State_NoChange, sim = meio || (o->state & QStyle::State_On);
    const qreal l = qMin(18, qMin(o->rect.width(), o->rect.height()));
    const QRectF r = centro(o->rect, l, l);
    const QColor tinta = sobre(t.destaque);

    if (v == V::Arco && !redonda && o->rect.width() >= CHAVINHA) {
        const QRectF k = centro(o->rect, CHAVINHA, l);
        p->setBrush(sim ? t.acento() : t.peca(0.36));
        p->drawRoundedRect(k, l / 2, l / 2);
        const qreal d = l - 6;
        const bool direita = (o->direction == Qt::RightToLeft) != bool(o->state & QStyle::State_On);
        const qreal cx = meio ? k.center().x() : direita ? k.right() - 3 - d / 2 : k.left() + 3 + d / 2;
        p->setBrush(sim ? tinta : QColor(Qt::white));
        if (meio)
            p->drawRoundedRect(QRectF(cx - 5, k.center().y() - 1.5, 10, 3), 1.5, 1.5);
        else
            p->drawEllipse(QPointF(cx, k.center().y()), d / 2, d / 2);
        if (focoTeclado(o))
            contorno(p, k.adjusted(-2, -2, 2, 2), l / 2 + 2, t.destaque, 1.5);
        return;
    }
    if (v == V::Arco && redonda) {
        p->setPen(QPen(sim ? t.acento() : misturar(t.janela, t.texto, t.mouse ? 0.7 : 0.5), 2));
        p->setBrush(Qt::NoBrush);
        p->drawEllipse(r.adjusted(1, 1, -1, -1));
        if (sim) {
            p->setPen(Qt::NoPen);
            p->setBrush(t.acento());
            p->drawEllipse(r.center(), l * 0.26, l * 0.26);
        }
        if (focoTeclado(o))
            contorno(p, r.adjusted(-2, -2, 2, 2), l / 2 + 2, t.destaque, 1.5);
        return;
    }

    const qreal canto = redonda ? l / 2 : v == V::Arco ? l * 0.36 : 5;
    const QPainterPath corpo = v == V::Porta && !redonda ? porta(r) : redondo(r, canto);
    if (v == V::Vidro) {
        vidro(p, corpo, sim ? t.acento() : t.vidroVazio(0.16), t, sim);
        p->setPen(Qt::NoPen);
    } else {
        p->setBrush(sim ? t.acento() : t.peca(0.32));
        p->drawPath(corpo);
    }
    if (sim && redonda) {
        p->setBrush(tinta);
        p->drawEllipse(r.center(), l * 0.2, l * 0.2);
    } else if (sim) {
        p->setBrush(Qt::NoBrush);
        p->setPen(QPen(tinta, l * 0.12, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
        const auto pt = [&](qreal a, qreal b) { return QPointF(r.x() + a * l, r.y() + b * l); };
        if (meio)
            p->drawLine(pt(0.3, 0.54), pt(0.7, 0.54));
        else
            p->drawPolyline(QPolygonF{pt(0.27, 0.55), pt(0.44, 0.72), pt(0.75, 0.37)});
    }
    if (focoTeclado(o))
        contorno(p, r.adjusted(-2, -2, 2, 2), l / 2 + 2, t.destaque, 1.5);
}
}

AlpendreEstilo::AlpendreEstilo(Visual visual) : QProxyStyle(base()), v(visual) { }

// No Arco e no Vidro a aba é uma peça solta: sobra um espaço entre ela e o quadro
QRect AlpendreEstilo::abaSolta(const QStyleOptionTab *a) const
{
    if (v == Visual::Porta)
        return a->rect;
    switch (a->shape) {
    case QTabBar::RoundedNorth:
    case QTabBar::TriangularNorth:
        return a->rect.adjusted(0, 0, 0, -FOLGA_ABA);
    case QTabBar::RoundedSouth:
    case QTabBar::TriangularSouth:
        return a->rect.adjusted(0, FOLGA_ABA, 0, 0);
    default:
        return a->rect;
    }
}

void AlpendreEstilo::drawPrimitive(PrimitiveElement e, const QStyleOption *o, QPainter *p, const QWidget *w) const
{
    switch (e) {
    case PE_PanelButtonCommand: {
        const auto *b = qstyleoption_cast<const QStyleOptionButton *>(o);
        botao(v, p, o, botaoCheio(o), b && (b->features & QStyleOptionButton::Flat));
        return;
    }
    case PE_FrameDefaultButton:
        return;
    case PE_IndicatorCheckBox:
    case PE_IndicatorItemViewItemCheck:
        marca(v, p, o, false);
        return;
    case PE_IndicatorRadioButton:
        marca(v, p, o, true);
        return;
    case PE_PanelLineEdit:
        // sem moldura é a caixa de texto de dentro de outra peça (número, lista)
        if (const auto *f = qstyleoption_cast<const QStyleOptionFrame *>(o); f && f->lineWidth > 0) {
            campo(v, p, o);
            return;
        }
        break;
    case PE_FrameLineEdit:
        campo(v, p, o);
        return;
    case PE_FrameTabWidget:
    case PE_FrameGroupBox: {
        const Tintas t(o);
        Pincel x(p, true);
        p->setBrush(misturar(t.janela, luz(t.janela) > 0.4 ? QColor(Qt::white) : t.texto, luz(t.janela) > 0.4 ? 0.66 : 0.04));
        p->drawRoundedRect(QRectF(o->rect), raioQuadro(v), raioQuadro(v));
        if (v == Visual::Vidro)
            contorno(p, QRectF(o->rect), raioQuadro(v), misturar(t.janela, t.texto, 0.2), 1);
        return;
    }
    default:
        break;
    }
    QProxyStyle::drawPrimitive(e, o, p, w);
}

void AlpendreEstilo::drawControl(ControlElement e, const QStyleOption *o, QPainter *p, const QWidget *w) const
{
    switch (e) {
    case CE_PushButtonBevel:
        if (const auto *b = qstyleoption_cast<const QStyleOptionButton *>(o)) {
            // a seta do menu sai junto com o texto, no Breeze
            botao(v, p, o, botaoCheio(o), b->features & QStyleOptionButton::Flat);
            return;
        }
        break;
    case CE_CheckBox:
        // o Breeze calcularia o lugar da caixa sem contar a largura da chavinha
        if (const auto *b = qstyleoption_cast<const QStyleOptionButton *>(o); b && v == Visual::Arco) {
            QStyleOptionButton c(*b);
            c.rect = subElementRect(SE_CheckBoxIndicator, o, w);
            drawPrimitive(PE_IndicatorCheckBox, &c, p, w);
            c.rect = subElementRect(SE_CheckBoxContents, o, w);
            proxy()->drawControl(CE_CheckBoxLabel, &c, p, w);
            return;
        }
        break;
    case CE_ProgressBar:
        if (const auto *b = qstyleoption_cast<const QStyleOptionProgressBar *>(o); b && b->maximum > b->minimum) {
            QStyleOptionProgressBar c(*b);
            c.rect = proxy()->subElementRect(SE_ProgressBarGroove, o, w);
            drawControl(CE_ProgressBarGroove, &c, p, w);
            drawControl(CE_ProgressBarContents, &c, p, w);
            if (b->textVisible) {
                c.rect = proxy()->subElementRect(SE_ProgressBarLabel, o, w);
                proxy()->drawControl(CE_ProgressBarLabel, &c, p, w);
            }
            return;
        }
        break;
    case CE_PushButtonLabel:
        if (const auto *b = qstyleoption_cast<const QStyleOptionButton *>(o); b && botaoCheio(o)) {
            QStyleOptionButton c(*b);
            const QColor tinta = sobre(Tintas(o).destaque);
            c.palette.setColor(QPalette::ButtonText, tinta);
            c.palette.setColor(QPalette::WindowText, tinta);
            QProxyStyle::drawControl(e, &c, p, w);
            return;
        }
        break;
    case CE_TabBarTabShape:
        if (const auto *a = qstyleoption_cast<const QStyleOptionTab *>(o)) {
            const Tintas t(o);
            const bool escolhida = o->state & State_Selected;
            if (v != Visual::Porta) {
                const QRectF r(abaSolta(a));
                Pincel x(p, t.ligado);
                if (v == Visual::Vidro) {
                    const QPainterPath c = redondo(r.adjusted(2, 1, -2, -1), raioPeca(v, r));
                    if (escolhida)
                        vidro(p, c, t.destaque, t, true);
                    else if (t.mouse)
                        vidro(p, c, t.peca(0.04), t, false);
                    return;
                }
                // Arco: trilho comum às abas, com a escolhida por cima
                const bool dePe = a->shape == QTabBar::RoundedWest || a->shape == QTabBar::RoundedEast
                    || a->shape == QTabBar::TriangularWest || a->shape == QTabBar::TriangularEast;
                const qreal g = raioPeca(v, r);
                const bool so = a->position == QStyleOptionTab::OnlyOneTab;
                bool ini = so || a->position == QStyleOptionTab::Beginning, fim = so || a->position == QStyleOptionTab::End;
                if (!dePe && a->direction == Qt::RightToLeft)
                    std::swap(ini, fim);
                p->setBrush(misturar(t.janela, t.texto, 0.12));
                p->drawPath(dePe ? forma(r, ini ? g : 0, ini ? g : 0, fim ? g : 0, fim ? g : 0)
                                 : forma(r, ini ? g : 0, fim ? g : 0, fim ? g : 0, ini ? g : 0));
                if (escolhida || t.mouse) {
                    const QRectF q = r.adjusted(3, 3, -3, -3);
                    p->setBrush(escolhida ? t.destaque : misturar(t.janela, t.texto, 0.22));
                    p->drawRoundedRect(q, raioPeca(v, q), raioPeca(v, q));
                }
                return;
            }
            if (!escolhida && !t.mouse)
                return;
            Pincel x(p, t.ligado);
            p->setBrush(escolhida ? t.destaque : misturar(t.janela, t.texto, 0.12));
            const QRectF r(o->rect);
            const qreal g = qMin(RAIO_ABA, qMin(r.width(), r.height()) / 2);
            switch (a->shape) {
            case QTabBar::RoundedSouth:
            case QTabBar::TriangularSouth:
                p->drawPath(forma(r.adjusted(1, 0, -1, 0), 0, 0, g, g));
                break;
            case QTabBar::RoundedWest:
            case QTabBar::TriangularWest:
                p->drawPath(forma(r.adjusted(0, 1, 0, -1), g, 0, 0, g));
                break;
            case QTabBar::RoundedEast:
            case QTabBar::TriangularEast:
                p->drawPath(forma(r.adjusted(0, 1, 0, -1), 0, g, g, 0));
                break;
            default:
                p->drawPath(forma(r.adjusted(1, 0, -1, 0), g, g, 0, 0));
            }
            return;
        }
        break;
    case CE_TabBarTabLabel:
        if (const auto *a = qstyleoption_cast<const QStyleOptionTab *>(o)) {
            QStyleOptionTab c(*a); // a posição do texto vem do subElementRect
            if (o->state & State_Selected) {
                const QColor tinta = sobre(Tintas(o).destaque);
                c.palette.setColor(QPalette::WindowText, tinta);
                c.palette.setColor(QPalette::ButtonText, tinta);
            }
            QProxyStyle::drawControl(e, &c, p, w);
            return;
        }
        break;
    case CE_ProgressBarGroove:
    case CE_ProgressBarContents:
        if (const auto *b = qstyleoption_cast<const QStyleOptionProgressBar *>(o); b && b->maximum > b->minimum) {
            const Tintas t(o);
            const bool deitada = o->state & State_Horizontal;
            QRectF r(o->rect);
            const qreal grossura = qMin<qreal>(10, deitada ? r.height() : r.width());
            r = deitada ? centro(o->rect, r.width(), grossura) : centro(o->rect, grossura, r.height());
            if (e == CE_ProgressBarContents) {
                const qreal parte = qBound(0.0, (qreal(b->progress) - b->minimum) / (qreal(b->maximum) - b->minimum), 1.0);
                if (parte <= 0)
                    return;
                if (deitada) {
                    const qreal l = qMax(grossura, r.width() * parte);
                    const bool daDireita = (b->direction == Qt::RightToLeft) != b->invertedAppearance;
                    r = QRectF(daDireita ? r.right() - l : r.left(), r.top(), l, r.height());
                } else {
                    const qreal a = qMax(grossura, r.height() * parte);
                    r = QRectF(r.left(), b->invertedAppearance ? r.top() : r.bottom() - a, r.width(), a);
                }
            }
            Pincel x(p, t.ligado);
            if (v == Visual::Vidro && e == CE_ProgressBarContents) {
                vidro(p, redondo(r, grossura / 2), t.destaque, t, true);
                return;
            }
            p->setBrush(e == CE_ProgressBarContents ? t.destaque : misturar(t.janela, t.texto, 0.16));
            p->drawRoundedRect(r, grossura / 2, grossura / 2);
            return;
        }
        break;
    default:
        break;
    }
    QProxyStyle::drawControl(e, o, p, w);
}

void AlpendreEstilo::drawComplexControl(ComplexControl cc, const QStyleOptionComplex *o, QPainter *p, const QWidget *w) const
{
    switch (cc) {
    case CC_ComboBox:
        if (const auto *c = qstyleoption_cast<const QStyleOptionComboBox *>(o)) {
            if (c->editable && c->frame)
                campo(v, p, o);
            else if (!c->editable) {
                QStyleOption b(*o);
                b.state &= ~State_On; // lista aberta não é botão ligado
                botao(v, p, &b, false, !c->frame);
            }
            Pincel x(p, o->state & State_Enabled);
            seta(p, proxy()->subControlRect(cc, o, SC_ComboBoxArrow, w), o->palette.color(QPalette::WindowText));
            return;
        }
        break;
    case CC_SpinBox:
        if (const auto *s = qstyleoption_cast<const QStyleOptionSpinBox *>(o)) {
            const Tintas t(o);
            if (s->frame)
                campo(v, p, o);
            if (s->buttonSymbols == QAbstractSpinBox::NoButtons)
                return;
            for (const auto sc : {SC_SpinBoxDown, SC_SpinBoxUp}) {
                const bool mais = sc == SC_SpinBoxUp;
                const bool pode = t.ligado
                    && (s->stepEnabled & (mais ? QAbstractSpinBox::StepUpEnabled : QAbstractSpinBox::StepDownEnabled));
                const QRect r = proxy()->subControlRect(cc, o, sc, w);
                Pincel x(p, pode);
                if (pode && t.mouse && (o->activeSubControls & sc)) {
                    p->setBrush(t.peca(0.08));
                    p->drawRoundedRect(QRectF(r).adjusted(1, 4, -1, -4), 5, 5);
                }
                p->setPen(QPen(t.texto, 1.6, Qt::SolidLine, Qt::RoundCap));
                const QPointF m = QRectF(r).center();
                p->drawLine(m - QPointF(4, 0), m + QPointF(4, 0));
                if (mais)
                    p->drawLine(m - QPointF(0, 4), m + QPointF(0, 4));
            }
            return;
        }
        break;
    case CC_Slider:
        if (const auto *s = qstyleoption_cast<const QStyleOptionSlider *>(o)) {
            if (o->subControls & SC_SliderTickmarks) {
                QStyleOptionSlider so(*s);
                so.subControls = SC_SliderTickmarks;
                QProxyStyle::drawComplexControl(cc, &so, p, w);
            }
            const Tintas t(o);
            const QRect trilho = proxy()->subControlRect(cc, o, SC_SliderGroove, w);
            const QRect puxador = proxy()->subControlRect(cc, o, SC_SliderHandle, w);
            const bool deitado = s->orientation == Qt::Horizontal;
            Pincel x(p, t.ligado);
            if (o->subControls & SC_SliderGroove) {
                const QRectF r = deitado ? centro(trilho, trilho.width(), 6) : centro(trilho, 6, trilho.height());
                p->setBrush(misturar(t.janela, t.texto, 0.16));
                p->drawRoundedRect(r, 3, 3);
                QRectF cheio = r;
                const QPointF m = QRectF(puxador).center();
                if (deitado) {
                    if (s->upsideDown)
                        cheio.setLeft(m.x());
                    else
                        cheio.setRight(m.x());
                } else if (s->upsideDown)
                    cheio.setTop(m.y());
                else
                    cheio.setBottom(m.y());
                p->setBrush(t.destaque);
                p->drawRoundedRect(cheio, 3, 3);
            }
            if (o->subControls & SC_SliderHandle) {
                const bool nele = o->activeSubControls & SC_SliderHandle;
                p->setOpacity(1); // desativado: o trilho não pode aparecer através do puxador
                const bool mexe = nele && t.mouse;
                const QColor apagado = misturar(t.janela, t.texto, 0.35);
                if (v == Visual::Arco) {
                    const QRectF r = centro(puxador, 18, 18);
                    p->setBrush(t.ligado ? (mexe ? misturar(t.janela, t.destaque, 0.35) : t.janela) : t.janela);
                    p->setPen(QPen(t.ligado ? t.destaque : apagado, 4));
                    p->drawEllipse(r.adjusted(2, 2, -2, -2));
                    if (focoTeclado(o))
                        contorno(p, r.adjusted(-1, -1, 1, 1), 10, t.texto, 1.5);
                    return;
                }
                if (v == Visual::Vidro) {
                    QRectF r = deitado ? centro(puxador, 24, 17) : centro(puxador, 17, 24);
                    if (r.left() < o->rect.left())
                        r.moveLeft(o->rect.left());
                    if (r.right() > o->rect.right() + 1)
                        r.moveRight(o->rect.right() + 1);
                    if (r.top() < o->rect.top())
                        r.moveTop(o->rect.top());
                    if (r.bottom() > o->rect.bottom() + 1)
                        r.moveBottom(o->rect.bottom() + 1);
                    QLinearGradient g(r.topLeft(), r.bottomLeft());
                    const QColor alto = t.ligado ? QColor(Qt::white) : apagado;
                    g.setColorAt(0, alto);
                    g.setColorAt(1, misturar(alto, mexe ? t.destaque : QColor(0x90, 0x98, 0xa0), 0.35));
                    p->setBrush(g);
                    p->setPen(QPen(misturar(t.janela, t.texto, 0.35), 1));
                    p->drawRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5), 8, 8);
                    if (focoTeclado(o))
                        contorno(p, r, 8.5, t.destaque, 2);
                    return;
                }
                const QRectF r = centro(puxador, 14, 19);
                p->setBrush(QColor(0, 0, 0, 50));
                p->drawPath(porta(r.translated(0, 1)));
                p->setBrush(!t.ligado ? apagado : mexe ? misturar(Qt::white, t.destaque, 0.18) : QColor(Qt::white));
                p->setPen(QPen(misturar(t.janela, t.texto, 0.3), 1));
                p->drawPath(porta(r));
                p->setPen(Qt::NoPen);
                p->setBrush(t.ligado ? t.destaque : misturar(t.janela, t.texto, 0.6));
                p->drawEllipse(QPointF(r.right() - 4, r.center().y() + 1.5), 1.5, 1.5);
                if (focoTeclado(o))
                    contorno(p, r.adjusted(-2, -2, 2, 2), 8, t.destaque, 1.5);
            }
            return;
        }
        break;
    case CC_GroupBox:
        if (const auto *g = qstyleoption_cast<const QStyleOptionGroupBox *>(o); g && (o->subControls & SC_GroupBoxFrame)) {
            QStyleOptionGroupBox c(*g);
            if (!(g->features & QStyleOptionFrame::Flat)) {
                c.rect = proxy()->subControlRect(cc, o, SC_GroupBoxFrame, w);
                drawPrimitive(PE_FrameGroupBox, &c, p, w);
                c.rect = o->rect;
            }
            c.subControls &= ~SC_GroupBoxFrame;
            QProxyStyle::drawComplexControl(cc, &c, p, w);
            return;
        }
        break;
    case CC_ToolButton:
        if (const auto *b = qstyleoption_cast<const QStyleOptionToolButton *>(o)) {
            const bool ligada = o->state & State_On;
            const bool solta = o->state & State_AutoRaise;
            const Tintas t(o);
            {
                Pincel x(p, t.ligado);
                const QRectF r(o->rect);
                const qreal raio = raioPeca(v, r);
                if (ligada || t.mouse || t.apertado || !solta) {
                    const QColor tinta = ligada ? misturar(t.janela, t.destaque, 0.45) : t.peca(solta ? 0.08 : 0.14);
                    if (v == Visual::Vidro) {
                        vidro(p, redondo(r, raio), tinta, t, false);
                    } else {
                        p->setBrush(tinta);
                        p->drawRoundedRect(r, raio, raio);
                    }
                }
                if (focoTeclado(o))
                    contorno(p, r, raio, t.destaque, 2);
            }
            // o fundo já saiu: o Breeze desenha só o ícone, o texto e a seta
            QStyleOptionToolButton c(*b);
            c.state &= ~(State_MouseOver | State_On | State_Sunken | State_HasFocus | State_KeyboardFocusChange);
            c.state |= State_AutoRaise;
            c.activeSubControls = SC_None;
            QProxyStyle::drawComplexControl(cc, &c, p, w);
            return;
        }
        break;
    default:
        break;
    }
    QProxyStyle::drawComplexControl(cc, o, p, w);
}

QRect AlpendreEstilo::subControlRect(ComplexControl cc, const QStyleOptionComplex *o, SubControl sc, const QWidget *w) const
{
    if (cc == CC_SpinBox) {
        const auto *s = qstyleoption_cast<const QStyleOptionSpinBox *>(o);
        if (s && s->buttonSymbols != QAbstractSpinBox::NoButtons) {
            const QRect r = o->rect;
            const int l = LARGURA_MAIS_MENOS, fim = r.right() + 1 - 3;
            QRect q;
            if (sc == SC_SpinBoxUp)
                q = QRect(fim - l, r.top(), l, r.height());
            else if (sc == SC_SpinBoxDown)
                q = QRect(fim - 2 * l, r.top(), l, r.height());
            else if (sc == SC_SpinBoxEditField) {
                const int m = !s->frame ? 0 : v == Visual::Arco ? 12 : 6, a = s->frame ? 4 : 0;
                q = QRect(r.left() + m, r.top() + a, r.width() - m - 2 * l - 3, r.height() - 2 * a);
            }
            if (q.isValid())
                return visualRect(o->direction, r, q);
        }
    }
    return QProxyStyle::subControlRect(cc, o, sc, w);
}

QSize AlpendreEstilo::sizeFromContents(ContentsType ct, const QStyleOption *o, const QSize &s, const QWidget *w) const
{
    QSize r = QProxyStyle::sizeFromContents(ct, o, s, w);
    if (ct == CT_SpinBox) {
        const auto *b = qstyleoption_cast<const QStyleOptionSpinBox *>(o);
        if (b && b->buttonSymbols != QAbstractSpinBox::NoButtons)
            r.setWidth(qMax(r.width(), s.width() + 2 * LARGURA_MAIS_MENOS + (v == Visual::Arco ? 18 : 12)));
    }
    if (ct == CT_CheckBox && v == Visual::Arco)
        // o Breeze soma a caixa dele, que tem o tamanho da bolinha de opção
        r.rwidth() += CAIXA_ARCO - QProxyStyle::subElementRect(SE_RadioButtonIndicator, o, w).width();
    if (ct == CT_TabBarTab && v != Visual::Porta) {
        const auto *a = qstyleoption_cast<const QStyleOptionTab *>(o);
        if (a && abaSolta(a) != a->rect)
            r.rheight() += FOLGA_ABA;
        else if (a && a->rect.isEmpty())
            r.rheight() += FOLGA_ABA;
    }
    return r;
}

QRect AlpendreEstilo::subElementRect(SubElement e, const QStyleOption *o, const QWidget *w) const
{
    if (v != Visual::Porta && (e == SE_TabBarTabLeftButton || e == SE_TabBarTabRightButton || e == SE_TabBarTabText)) {
        if (const auto *a = qstyleoption_cast<const QStyleOptionTab *>(o)) {
            QStyleOptionTab c(*a);
            c.rect = abaSolta(a);
            return QProxyStyle::subElementRect(e, &c, w);
        }
    }
    if (v == Visual::Arco && o && (e == SE_CheckBoxIndicator || e == SE_CheckBoxContents)) {
        const QRect r = o->rect;
        const int fim = CAIXA_ARCO + proxy()->pixelMetric(PM_CheckBoxLabelSpacing, o, w);
        return visualRect(o->direction, r,
                          e == SE_CheckBoxIndicator ? QRect(r.left(), r.top(), CAIXA_ARCO, r.height())
                                                    : r.adjusted(fim, 0, 0, 0));
    }
    return QProxyStyle::subElementRect(e, o, w);
}

int AlpendreEstilo::pixelMetric(PixelMetric m, const QStyleOption *o, const QWidget *w) const
{
    // Nos programas em QML (Configurações) é esta medida que afasta o texto da chavinha.
    // Nas listas a caixa continua pequena.
    if (m == PM_IndicatorWidth && v == Visual::Arco && !qobject_cast<const QAbstractItemView *>(w))
        return CAIXA_ARCO;
    return QProxyStyle::pixelMetric(m, o, w);
}

// ---- fundo das janelas em vidro (só no visual Vidro) ----
// Só o fundo fica translúcido; texto, ícones e botões continuam sólidos. O desfoque é o do KWin.
namespace
{
// Vídeo, 3D e telas do próprio sistema: fundo translúcido ali dá defeito ou atrapalha
bool programaSolido()
{
    static const bool solido = [] {
        static const QLatin1String fora[] = {
            QLatin1String("plasmashell"), QLatin1String("ksplashqml"), QLatin1String("kscreenlocker_greet"),
            QLatin1String("ksmserver-logout-greeter"), QLatin1String("kwin_wayland"), QLatin1String("kwin_x11"),
            QLatin1String("spectacle"), QLatin1String("vlc"), QLatin1String("smplayer"), QLatin1String("dragon"),
            QLatin1String("kaffeine"), QLatin1String("kdenlive"), QLatin1String("obs"), QLatin1String("krita"),
            QLatin1String("VirtualBox"), QLatin1String("VirtualBoxVM"), QLatin1String("calamares"),
            // quase toda em QML, que cobre o fundo: só a faixa dos botões ficaria em vidro
            QLatin1String("systemsettings"), QLatin1String("kinfocenter")};
        const QString nome = QCoreApplication::applicationFilePath().section(QLatin1Char('/'), -1);
        return std::any_of(std::begin(fora), std::end(fora), [&](QLatin1String f) { return nome == f; });
    }();
    return solido;
}

bool podeVirarVidro(const QWidget *w)
{
    if (!w->isWindow() || !(qobject_cast<const QMainWindow *>(w) || qobject_cast<const QDialog *>(w)))
        return false;
    if (w->testAttribute(Qt::WA_TranslucentBackground) || w->testAttribute(Qt::WA_NoSystemBackground)
        || w->testAttribute(Qt::WA_OpaquePaintEvent) || w->testAttribute(Qt::WA_PaintOnScreen)
        || w->windowFlags().testFlag(Qt::FramelessWindowHint) || w->graphicsProxyWidget())
        return false;
    // A transparência é decidida quando a janela nasce. Muitos programas (o Dolphin, por exemplo) já chegam aqui com
    // ela criada, ainda escondida: dá para refazê-la. Já na tela, ou com janelas dentro dela, fica sólida até reabrir.
    if (w->testAttribute(Qt::WA_WState_Created)
        && (w->isVisible() || !w->windowHandle() || !w->windowHandle()->findChildren<QWindow *>().isEmpty()))
        return false;
    const QString plataforma = QGuiApplication::platformName();
    return plataforma == QLatin1String("wayland") || plataforma == QLatin1String("xcb");
}

// Sem o desfoque ligado, a janela continua sólida: texto de trás misturado com o da frente não se lê
bool temDesfoque()
{
    return KWindowEffects::isEffectAvailable(KWindowEffects::BlurBehind)
        && (QGuiApplication::platformName() != QLatin1String("xcb") || KX11Extras::compositingActive());
}

bool ehLista(const QWidget *w)
{
    const QWidget *pai = w->parentWidget();
    return pai && w->autoFillBackground() && w->backgroundRole() == QPalette::Base
        && (pai->inherits("KItemListContainerViewport")
            || (qobject_cast<const QAbstractItemView *>(pai) && qobject_cast<const QAbstractItemView *>(pai)->viewport() == w));
}

// O desfoque não pode passar dos cantos de baixo, que o KWin arredonda (os de cima são da barra de título)
void pedirDesfoque(QWidget *w)
{
    QWindow *janela = w->windowHandle();
    if (!janela)
        return;
    const int l = w->width(), a = w->height(), r = RAIO_JANELA;
    QRegion area(0, 0, l, a);
    for (int y = 0; y < r && l > 2 * r && a > 2 * r; ++y) {
        const int fora = r - int(std::sqrt(qreal(r * r - y * y)));
        const int linha = a - r + y;
        area -= QRect(0, linha, fora, 1);
        area -= QRect(l - fora, linha, fora, 1);
    }
    KWindowEffects::enableBlurBehind(janela, true, area);
}
}

void AlpendreEstilo::polish(QWidget *w)
{
    QProxyStyle::polish(w);
    if (v != V::Vidro || programaSolido())
        return;
    if (podeVirarVidro(w)) {
        w->setProperty(JANELA_DE_VIDRO, true);
        if (w->windowHandle())
            w->windowHandle()->destroy();  // o Qt a cria de novo ao mostrar, agora com transparência
        w->setAttribute(Qt::WA_TranslucentBackground);
        w->installEventFilter(this);
        temDesfoque();  // no Wayland a resposta demora um instante: pergunta já
    } else if (ehLista(w)) {
        w->setProperty(LISTA_DE_VIDRO, true);
        w->setAutoFillBackground(false);
        w->installEventFilter(this);
    }
}

void AlpendreEstilo::unpolish(QWidget *w)
{
    if (w->property(JANELA_DE_VIDRO).toBool()) {
        w->removeEventFilter(this);
        w->setProperty(JANELA_DE_VIDRO, QVariant());
        w->setAttribute(Qt::WA_TranslucentBackground, false);
        w->setAttribute(Qt::WA_NoSystemBackground, false);
        if (w->windowHandle())
            KWindowEffects::enableBlurBehind(w->windowHandle(), false);
    } else if (w->property(LISTA_DE_VIDRO).toBool()) {
        w->removeEventFilter(this);
        w->setProperty(LISTA_DE_VIDRO, QVariant());
        w->setAutoFillBackground(true);
    }
    QProxyStyle::unpolish(w);
}

bool AlpendreEstilo::eventFilter(QObject *o, QEvent *e)
{
    if (e->type() == QEvent::Paint || e->type() == QEvent::Show || e->type() == QEvent::Resize) {
        auto *w = qobject_cast<QWidget *>(o);
        const bool janela = w && w->property(JANELA_DE_VIDRO).toBool();
        if (e->type() != QEvent::Paint) {
            if (janela) {
                pedirDesfoque(w);
                if (e->type() == QEvent::Show && !temDesfoque())
                    QTimer::singleShot(300, w, [w] { w->update(); });
            }
        } else if (janela || (w && w->property(LISTA_DE_VIDRO).toBool())) {
            const bool vidro = w->window()->property(JANELA_DE_VIDRO).toBool() && temDesfoque();
            QBrush fundo = w->palette().brush(janela ? QPalette::Window : QPalette::Base);
            if (vidro && fundo.style() == Qt::SolidPattern) {
                QColor c = fundo.color();
                c.setAlphaF(c.alphaF() * (janela ? VIDRO_JANELA : VIDRO_LISTA));
                fundo.setColor(c);
            }
            QPainter p(w);
            if (janela)
                p.setCompositionMode(QPainter::CompositionMode_Source);
            p.fillRect(static_cast<QPaintEvent *>(e)->rect(), fundo);
        }
    }
    return QProxyStyle::eventFilter(o, e);
}
