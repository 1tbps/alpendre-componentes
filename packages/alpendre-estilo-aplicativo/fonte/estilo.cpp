#include "estilo.h"
#include <QPainter>
#include <QPainterPath>
#include <QStyleFactory>
#include <QStyleOption>
#include <cmath>

namespace
{
constexpr qreal RAIO = 8, RAIO_QUADRO = 12, RAIO_ABA = 14;
constexpr int LARGURA_MAIS_MENOS = 26;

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

void campo(QPainter *p, const QStyleOption *o)
{
    const Tintas t(o);
    Pincel x(p, t.ligado);
    const QRectF r(o->rect);
    p->setBrush(o->palette.color(QPalette::Base));
    p->drawRoundedRect(r, RAIO, RAIO);
    const bool foco = t.ligado && (o->state & QStyle::State_HasFocus);
    contorno(p, r, RAIO, foco ? t.destaque : t.mouse ? misturar(t.linha(), t.destaque, 0.6) : t.linha(), foco ? 2 : 1);
}

void botao(QPainter *p, const QStyleOption *o, bool cheio, bool plano)
{
    const Tintas t(o);
    Pincel x(p, t.ligado);
    const QRectF r(o->rect);
    if (cheio || !plano || t.mouse || t.apertado) {
        p->setBrush(cheio ? t.acento() : t.peca());
        p->drawRoundedRect(r, RAIO, RAIO);
    }
    if (focoTeclado(o))
        contorno(p, r, RAIO, cheio ? sobre(t.destaque) : t.destaque, 2);
}

bool botaoCheio(const QStyleOption *o)
{
    if (o->state & QStyle::State_On)
        return true;
    const auto *b = qstyleoption_cast<const QStyleOptionButton *>(o);
    return b && (b->features & QStyleOptionButton::DefaultButton) && (o->state & QStyle::State_Enabled);
}

void marca(QPainter *p, const QStyleOption *o, bool redonda)
{
    const Tintas t(o);
    Pincel x(p, t.ligado);
    const bool meio = o->state & QStyle::State_NoChange, sim = meio || (o->state & QStyle::State_On);
    const qreal l = qMin(18, qMin(o->rect.width(), o->rect.height()));
    const QRectF r = centro(o->rect, l, l);
    p->setBrush(sim ? t.acento() : t.peca(0.32));
    if (redonda)
        p->drawEllipse(r);
    else
        p->drawPath(porta(r));
    const QColor tinta = sobre(t.destaque);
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

AlpendreEstilo::AlpendreEstilo() : QProxyStyle(base()) { }

void AlpendreEstilo::drawPrimitive(PrimitiveElement e, const QStyleOption *o, QPainter *p, const QWidget *w) const
{
    switch (e) {
    case PE_PanelButtonCommand: {
        const auto *b = qstyleoption_cast<const QStyleOptionButton *>(o);
        botao(p, o, botaoCheio(o), b && (b->features & QStyleOptionButton::Flat));
        return;
    }
    case PE_FrameDefaultButton:
        return;
    case PE_IndicatorCheckBox:
    case PE_IndicatorItemViewItemCheck:
        marca(p, o, false);
        return;
    case PE_IndicatorRadioButton:
        marca(p, o, true);
        return;
    case PE_PanelLineEdit:
        // sem moldura é a caixa de texto de dentro de outra peça (número, lista)
        if (const auto *f = qstyleoption_cast<const QStyleOptionFrame *>(o); f && f->lineWidth > 0) {
            campo(p, o);
            return;
        }
        break;
    case PE_FrameLineEdit:
        campo(p, o);
        return;
    case PE_FrameTabWidget:
    case PE_FrameGroupBox: {
        const Tintas t(o);
        Pincel x(p, true);
        p->setBrush(misturar(t.janela, luz(t.janela) > 0.4 ? QColor(Qt::white) : t.texto, luz(t.janela) > 0.4 ? 0.66 : 0.04));
        p->drawRoundedRect(QRectF(o->rect), RAIO_QUADRO, RAIO_QUADRO);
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
            botao(p, o, botaoCheio(o), b->features & QStyleOptionButton::Flat);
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
        if (const auto *a = qstyleoption_cast<const QStyleOptionTab *>(o); a && (o->state & State_Selected)) {
            QStyleOptionTab c(*a);
            const QColor tinta = sobre(Tintas(o).destaque);
            c.palette.setColor(QPalette::WindowText, tinta);
            c.palette.setColor(QPalette::ButtonText, tinta);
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
                campo(p, o);
            else if (!c->editable) {
                QStyleOption b(*o);
                b.state &= ~State_On; // lista aberta não é botão ligado
                botao(p, &b, false, !c->frame);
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
                campo(p, o);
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
                const QRectF r = centro(puxador, 14, 19);
                p->setOpacity(1); // desativado: o trilho não pode aparecer através da porta
                p->setBrush(QColor(0, 0, 0, 50));
                p->drawPath(porta(r.translated(0, 1)));
                p->setBrush(!t.ligado ? misturar(t.janela, t.texto, 0.35) : nele && t.mouse ? misturar(Qt::white, t.destaque, 0.18) : QColor(Qt::white));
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
                if (ligada || t.mouse || t.apertado || !solta) {
                    p->setBrush(ligada ? misturar(t.janela, t.destaque, 0.45) : t.peca(solta ? 0.08 : 0.14));
                    p->drawRoundedRect(QRectF(o->rect), RAIO, RAIO);
                }
                if (focoTeclado(o))
                    contorno(p, QRectF(o->rect), RAIO, t.destaque, 2);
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
                const int m = s->frame ? 6 : 0, v = s->frame ? 3 : 0;
                q = QRect(r.left() + m, r.top() + v, r.width() - m - 2 * l - 3, r.height() - 2 * v);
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
            r.setWidth(qMax(r.width(), s.width() + 2 * LARGURA_MAIS_MENOS + 12));
    }
    return r;
}
