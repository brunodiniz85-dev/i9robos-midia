# Ferramenta de carrossel @i9robos

Gera as imagens 1080x1350 dos carrosséis (fundo escuro, destaque âmbar, logo branca).

    pip install playwright   # Chromium já costuma estar disponível
    python3 render_carrossel.py exemplo-agenda.json saida logo.png

O JSON tem um nome por carrossel e uma lista de telas. Tipos de tela:
- cover: lab, t, p (use [[texto]] para destacar em âmbar)
- stat: num (opcional), lab, t, p
- list: lab, t, items[]
- cards: lab, t, items[[titulo, texto], ...]
- cta: lab, t, p, btn

A última tela recebe o aviso: "Conteúdo informativo, não é recomendação de investimento. Day trade envolve risco..."
As fontes são Inter/Inter Display, em /usr/share/fonts/opentype/inter/.
