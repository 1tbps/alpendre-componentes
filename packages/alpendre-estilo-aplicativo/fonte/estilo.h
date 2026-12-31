// Estilo de aplicativo do Alpendre OS. Apoia-se no Breeze: o que não é desenhado aqui sai como no Breeze.
#pragma once
#include <QProxyStyle>

class QStyleOptionTab;

class AlpendreEstilo : public QProxyStyle
{
    Q_OBJECT
public:
    enum class Visual { Porta, Arco, Vidro };
    explicit AlpendreEstilo(Visual);
    void drawPrimitive(PrimitiveElement, const QStyleOption *, QPainter *, const QWidget *) const override;
    void drawControl(ControlElement, const QStyleOption *, QPainter *, const QWidget *) const override;
    void drawComplexControl(ComplexControl, const QStyleOptionComplex *, QPainter *, const QWidget *) const override;
    QRect subControlRect(ComplexControl, const QStyleOptionComplex *, SubControl, const QWidget *) const override;
    QSize sizeFromContents(ContentsType, const QStyleOption *, const QSize &, const QWidget *) const override;
    QRect subElementRect(SubElement, const QStyleOption *, const QWidget *) const override;
    int pixelMetric(PixelMetric, const QStyleOption *, const QWidget *) const override;
    using QProxyStyle::polish;
    using QProxyStyle::unpolish;
    void polish(QWidget *) override;
    void unpolish(QWidget *) override;
    bool eventFilter(QObject *, QEvent *) override;

private:
    QRect abaSolta(const QStyleOptionTab *) const;
    const Visual v;
};
