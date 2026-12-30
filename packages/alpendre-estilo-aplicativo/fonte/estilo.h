// Estilo de aplicativo do Alpendre OS. Apoia-se no Breeze: o que não é desenhado aqui sai como no Breeze.
#pragma once
#include <QProxyStyle>

class AlpendreEstilo : public QProxyStyle
{
    Q_OBJECT
public:
    AlpendreEstilo();
    void drawPrimitive(PrimitiveElement, const QStyleOption *, QPainter *, const QWidget *) const override;
    void drawControl(ControlElement, const QStyleOption *, QPainter *, const QWidget *) const override;
    void drawComplexControl(ComplexControl, const QStyleOptionComplex *, QPainter *, const QWidget *) const override;
    QRect subControlRect(ComplexControl, const QStyleOptionComplex *, SubControl, const QWidget *) const override;
    QSize sizeFromContents(ContentsType, const QStyleOption *, const QSize &, const QWidget *) const override;
};
