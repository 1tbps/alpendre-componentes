#!/usr/bin/env python3
"""Gera os toques de tecla e a barra de espaço do Alpendre Digitação, sem nenhuma gravação.

    python3 sons/gerar-teclas.py [pasta]     (padrão: data/sons)

Cada toque é a soma de peças de máquina de escrever calculadas aqui: o estalo da tecla, a haste de metal
batendo no rolo (modos amortecidos entre 1 e 10 kHz), o corpo da máquina e o "tic" do escape do carro.
Resultado sempre igual (sementes fixas). Domínio público (CC0 1.0 Universal). Requer numpy e scipy.
"""
import os
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

TAXA = 44100
SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "sons")
PICO = 0.25


def faixa(x, a, b):
    return sosfilt(butter(2, [a, b], "bandpass", fs=TAXA, output="sos"), x)


def batida(g, n, inicio, tom, queda, forca, modos=26):
    """metal contra o rolo: muitos modos curtos, cada um com a sua fase, e um sopro de ruído"""
    x = np.zeros(n)
    i = int(inicio * TAXA)
    t = np.arange(n - i) / TAXA
    f = np.exp(g.uniform(np.log(1500), np.log(9500), modos)) * tom
    peso = np.exp(-0.5 * (np.log(f / (4900 * tom)) / 0.42) ** 2) + 0.06
    for fk, pk in zip(f, peso):
        q = queda * g.uniform(0.6, 1.6) * (4000 / fk) ** 0.35
        x[i:] += pk * g.uniform(0.5, 1.0) * np.sin(2 * np.pi * fk * t + g.uniform(0, 2 * np.pi)) * np.exp(-t / q)
    sopro = faixa(g.normal(size=n - i), 2300 * tom, 8200 * tom) * np.exp(-t / (queda * 0.8))
    x = x / np.abs(x).max()
    x[i:] += 0.9 * sopro / np.abs(sopro).max()
    return forca * x


def tecla(semente, tom=1.0, dur=0.12):
    g = np.random.default_rng(semente)
    n = int(dur * TAXA)
    t = np.arange(n) / TAXA
    x = batida(g, n, 0.0025, tom, 0.0050, 1.0)
    x += batida(g, n, 0.0025 + g.uniform(0.003, 0.006), tom, 0.0062, g.uniform(0.40, 0.65))      # a haste repica
    x += batida(g, n, g.uniform(0.036, 0.046), tom * 1.05, 0.008, g.uniform(0.05, 0.08))         # volta da haste
    x += batida(g, n, g.uniform(0.064, 0.076), tom * 0.9, 0.008, g.uniform(0.05, 0.075))         # escape do carro
    t1 = np.maximum(t - 0.0025, 0)
    for f, a, q in ((250, .03, .012), (520, .06, .010), (980, .11, .009), (1700, .20, .009)):                         # corpo da máquina
        x += a * np.sin(2 * np.pi * f * tom * g.uniform(.92, 1.08) * t1) * np.exp(-t1 / q)
    x += 0.085 * faixa(g.normal(size=n), 900 * tom, 7000 * tom) * np.exp(-t / 0.09)                # vibração do metal
    e = np.ones(n)
    e[:44] = np.linspace(0, 1, 44)
    c = int(0.04 * TAXA)
    e[-c:] = np.linspace(1, 0, c) ** 2
    x *= e
    return x / np.abs(x).max() * PICO


def gravar(pasta, nome, x):
    with wave.open(os.path.join(pasta, nome + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(TAXA)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def main():
    pasta = sys.argv[1] if len(sys.argv) > 1 else SAIDA
    os.makedirs(pasta, exist_ok=True)
    for k, (s, tom) in enumerate(((11, 1.0), (12, 0.98), (23, 1.03), (14, 0.95), (35, 0.96), (16, 1.01))):
        gravar(pasta, f"tecla{k + 1}", tecla(s, tom))
    gravar(pasta, "espaco", tecla(21, 0.80, 0.16) * 0.9)     # mais grave e mais longo


if __name__ == "__main__":
    main()
