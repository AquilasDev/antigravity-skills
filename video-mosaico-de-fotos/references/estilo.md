# Estilo: mosaico de fotos

## As 3 marcas

1. **Uma foto, várias versões alinhadas.** O objeto não se mexe. Cada versão é a mesma imagem no mesmo registro de pixels, então qualquer bloco pode trocar sem o objeto "pular".
2. **Troca seca a ~10 qps.** Os blocos acendem e apagam a cada 2–4 quadros (média 3 a 30 qps). Sem easing, sem fade e sem deslize.
3. **Versões glitch** misturadas às versões "naturais": negativo de tinta, iridescente e código de barras.

## Versões (camadas)

| versão | arquivo | como é | peso típico |
|---|---|---|---|
| original | `original.png` | a foto recortada (copa + galhos), fundo transparente | base |
| galhos | `galhos.png` | só galhos e tronco: a cor da folha/flor some | 2–3 |
| recolor | `recolor.png` | folhas/flores recoloridas para outro matiz (verde, ferrugem), copa 1–2 px mais cheia | 2 |
| tinta | `tinta.png` | mancha preta = silhueta dilatada 16 px com contorno ondulado; galhos viram contorno branco fino; bordas finas brancas; pontinhos de cor onde havia flor | 1,5–3 |
| smear | `smear.png` | a tinta esticada na horizontal em faixas de 3–18 px (datamosh) | 0,6–1,5 |
| barras | `barras.png` | silhueta pixelada (degraus de 14 px) preta com colunas de pontos brancos a cada 9 px | 1,4–2 |
| iridescente | `iri.jpg`, `iri2.jpg` | filme holográfico; retangular (`iri_ret`) ou com a forma da copa (`iri_sil`) | 1 |
| céu claro | `ceu_claro.jpg` + galhos a 40% | retângulo pálido, "vidro" estourado | 0,5–0,7 |
| céu escuro | `ceu_escuro.jpg` | azul profundo; também vira base por ~0,6 s | 0,8–1 |

## Paleta (da referência)

- Céu: `#7692bb`, `#96a4c6`, nuvens `#c9c9d0`, sombras `#425b91`; versão escura `#2a4990` / `#102316` nas sombras.
- Capim: `#538675`, `#46544d` (verde-petróleo, muito desfocado).
- Pretos esmagados `#000`–`#24242b`; faixas pretas puras.
- Iridescente: creme `#f7e6d6`, rosa `#f9ccd1`, magenta `#ed59b3`, roxo `#4d2980`, ciano `#26bfd1`, menta `#99f2d9`, amarelo `#faeb73`.
- No exemplo, a cor do tema (amarelo do ipê `#f6c915`) aparece só no objeto e no ladrilho do subtítulo.

O `versoes.py ceu` mapeia a luminância do céu numa rampa com essas cores (`CEUS` no script): qualquer foto de nuvens vira o céu da referência.

## Composição 9:16 (1080×1920)

- Faixas pretas de 78 px (4%) em cima e embaixo.
- Objeto centralizado ocupando ~100% da largura; copa entre ~15% e ~70% da altura; tronco visível ~200 px antes do capim.
- Capim a partir de ~1530 px (16% de baixo), com o topo esfumado; desfoque forte.
- Grade de 90 px (12 colunas). Blocos e ladrilhos de texto obedecem à mesma grade.
- Rótulo de fase em cima à esquerda (célula 1,1; 4×1). Título embaixo sobre o capim (células 1,17; 10×2), subtítulo logo abaixo (1,19; 6×1).

## Tipografia

A referência não tem texto. Quando o vídeo precisa de texto:

- **Nome/título:** Instrument Serif itálico 400, ~170 px, branco em ladrilho preto. O tamanho é medido no SETUP para caber em 10 células.
- **Rótulos e subtítulo:** JetBrains Mono 500–600, 32–34 px, caixa-alta, espaçamento .12–.14em. Use branco no preto, ou preto num ladrilho da cor do tema.
- **Créditos:** JetBrains Mono 16 px, branco 62%, na faixa preta de baixo.

## Acabamento

Grão (`K.grain`, opacidade .12, overlay), vinheta azul-escura leve (.3), contraste alto já gravado nas versões (`gradar` no `versoes.py`) e empurrão de câmera de 3,5% ao longo do vídeo, quase imperceptível.
