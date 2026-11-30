---
name: video-mosaico-de-fotos
description: Cria vídeos curtos (reels/shorts/TikTok 9:16) no estilo "mosaico de fotos" — a MESMA foto real (uma árvore, um prédio, um rosto de estátua, uma paisagem) aparece em várias versões alinhadas (estações do ano, galhos nus, negativo de tinta, filme iridescente holográfico, código de barras) e um mosaico de blocos retangulares de uma grade troca essas versões a ~10 vezes por segundo, seco, sem easing, sobre céu lilás e capim desfocado com faixas pretas de cinema. Páginas HTML quadro a quadro (canvas + GSAP + Playwright + ffmpeg), fotos livres do Wikimedia Commons, versões geradas por script e som sintetizado. Use quando pedirem "mosaico de fotos", "glitch de estações", "árvore mudando de estação", "blocos que trocam", "datamosh limpo", "grid glitch", "antes e depois em blocos", "time-lapse em mosaico", ou mandarem referência nesse visual pedindo "nesse estilo". Difere da irmã video-laminas-de-especimes, que folheia exemplares DIFERENTES em tela cheia.
---

# Vídeo em mosaico de fotos

## Instalação (automática, uma vez por máquina)

> **No Windows:** onde estiver `python3`, use **`py -3`** (`python3` não existe no Windows e abre a Microsoft
> Store). Na primeira vez, o caminho mais simples é o `instalar.bat` na raiz do zip. As barras `/` dos caminhos
> podem ficar como estão: o Python aceita barra normal no Windows.

1. Rode `python3 <pasta desta skill>/scripts/preparar.py`. Ele confere tudo e lista o que falta (código 0 = pronto, 3 = falta algo).
2. Se faltar algo, mostre a lista ao usuário e, com o ok dele, rode o mesmo comando com `--instalar`: ele copia a skill para `~/.gemini/config/skills/`, instala os programas pelo gerenciador do sistema e as bibliotecas Python num ambiente próprio (`~/.skills/venv`).
3. Rode os scripts com o Python que ele imprimir na linha `PYTHON=` (também gravado em `~/.skills/ambiente.json`).

Três coisas fazem o estilo ser reconhecido:

1. **A mesma foto em várias versões alinhadas.** O objeto fica parado, no mesmo lugar, e só o "estado" dele muda: folhas, galhos nus, flores, negativo, iridescente, barras. Como as versões estão no mesmo registro, o tronco continua de um bloco para o outro.
2. **Troca seca a ~10 qps.** Blocos retangulares presos a uma grade acendem e apagam a cada 2–4 quadros, sem easing nem deslize. O mosaico pisca o tempo todo, e a "versão de base" por baixo troca a cada 0,5–2 s.
3. **As versões glitch.** Negativo de tinta (mancha preta com contorno ondulado e galhos brancos finos), iridescente holográfico (rosa-creme, ciano, magenta, amarelo, roxo) e código de barras (silhueta pixelada com colunas de pontos brancos), sobre céu lilás-azulado e capim desfocado, com faixas pretas em cima e embaixo.

Funciona porque o olho reconhece o objeto pela forma enquanto a pele dele muda; a troca rápida vira uma "passagem do tempo" sem precisar de corte.

Veja `assets/exemplo.mp4` (7 s, "ipê-amarelo — a árvore que floresce na seca"). O código está em `assets/projeto/videos/exemplo-ipe-amarelo/index.html` e é o ponto de partida de todo vídeo novo.

## Preparar o projeto (uma vez por pasta)

```
python3 <caminho-da-skill>/scripts/setup.py <pasta-do-projeto>
```

Roda igual no Mac, no Linux e no Windows (não precisa de bash). Ele confere `ffmpeg`/`ffprobe` e um
Node ≥ 20, copia o projeto para a pasta, roda `npm install`, baixa o Chromium do Playwright, cria o
venv em `audio/.venv` com numpy/scipy/pillow, copia as ferramentas para `tools/` e grava
`tools/ambiente.json`. No fim imprime:

```
PYTHON=<python do venv do projeto>     ← chamado de $P daqui para a frente
NODE=<o Node >= 20 que ele achou>
```

Daí em diante **todo comando roda da raiz do projeto** com esse `$P`
(`audio/.venv/bin/python` no Mac e no Linux, `audio\.venv\Scripts\python.exe` no Windows).
O motor é chamado por `$P tools/render.py <nn> [...]`, que acha o Node sozinho, passa pela trava de
máquina e repassa o resto dos argumentos ao `render.mjs`.

## Fluxo

1. **Roteiro.** Escolha o objeto e os 3–4 estados que contam a história (ex.: folhas → galhos → flores; obra → prédio pronto → ruína). Escreva a tabela `T` de tempos com as fases do mosaico (modelo em `references/movimento.md`): respiro → base troca → base troca → título → trecho rápido → clímax do negativo.
2. **Fotos.** Uma foto principal do objeto **isolado contra o céu** (fundo liso ajuda a separar por cor), mais um céu nublado e 2–3 chãos (capim verde, capim seco, chão com flores/folhas). Use `tools/commons.py` (só CC0, PD, CC BY, CC BY-SA; crédito no vídeo). Ver `references/receitas.md`, "Fotos".
3. **Versões.** Gere tudo alinhado no quadro com `tools/versoes.py`:
   ```bash
   P=<o PYTHON impresso pelo setup.py>; I=videos/02-x/img
   $P tools/versoes.py arvore foto.jpg $I --escala 1.45 --x 5 --y 56 --folha 28,70 --recolor 100 --corte 1225 --prova
   $P tools/versoes.py ceu ceu.jpg $I/ceu --caixa 0,0,.62,.86          # _azul _claro _escuro
   $P tools/versoes.py chao capim.jpg $I/capim.png --caixa 0,.42,1,1 --desfoque 6
   $P tools/versoes.py iridescente $I/iri.jpg --seed 3
   ```
   Abra `previews/versoes.jpg` e confira: original, galhos, recolor, tinta, smear e barras têm de cair exatamente uma sobre a outra.
4. **Montar.** `cp -R videos/exemplo-ipe-amarelo videos/<nn-nome>`, troque `LOOKS`, `FASES`, `T`, textos e créditos. Mantenha a gramática (`references/estilo.md`).
5. **Preview.** `$P tools/render.py <nn> --at=0.5,1.8,3,4.4,5.5,6.8` e abra `previews/<nn-nome>.jpg`. Se tiver a referência, compare: `$P tools/analisar.py comparar ref.mp4 out/<nn-nome>.mp4 previews/comparar.jpg`.
6. **Som e render.** `$P tools/render.py <nn> --at=1` (grava `cues.json`) → `$P audio/synth.py <nn>` → `$P tools/render.py <nn>` → `out/<nn-nome>.mp4`. Ver `references/audio.md`.

## Regras do motor

- Tudo é função do tempo: o mosaico é recalculado em `onTick(t => …)` a partir do passo `MO.passoEm(ts, t)`. Nada de animação CSS, `setTimeout`, `requestAnimationFrame` ou `Math.random()` (use `K.rng(seed)`). O render pula para qualquer instante; se algo depender do quadro anterior, quebra.
- Os blocos de todos os passos são gerados de uma vez no carregamento (`MO.gerar`), com sementes fixas. Mudar uma fase muda os blocos dali em diante. Isso é esperado.
- Imagens entram via `MO.carregar` **dentro do `SETUP`** (o render espera o SETUP antes do primeiro quadro).
- Ordem de desenho de cada bloco: céu → objeto → fx → chão. O capim fica sempre na frente, cobrindo o pé do tronco.
- O texto mora em **ladrilhos da grade** (`MO.ladrilho`) e acende célula a célula no mesmo passo do mosaico. Nunca anime texto com fade ou deslize; isso quebra o estilo.
- Fotos ampliadas mais de ~1,5× ficam moles; prefira fotos com o objeto ocupando a largura toda.

## Armadilhas já vistas

- **Bloco fixo que some.** Em `fixos`, `w` e `h` são em células; a biblioteca converte. Não passe pixels.
- **Céu entrando na copa.** O Vision recorta a copa com o céu junto. O `versoes.py arvore` separa por cor (folha/flor na faixa `--folha`, galho escuro, céu azul ou branco); confira `previews/versoes.jpg`.
- **Chão grudado na árvore.** Se a foto tem chão, passe `--corte <y do horizonte na foto>`; senão o capim e as árvores do fundo entram na silhueta.
- **Iridescente em todo lugar.** Ele chama muita atenção. Use peso 1 contra 2–3 das versões de estação, como na referência.

## Arquivos

- `assets/projeto/lib/mosaico.js`: a biblioteca do estilo (`window.MO`; API em `references/receitas.md`).
- `scripts/versoes.py`: gera as versões alinhadas (árvore, céu, chão, iridescente).
- `references/estilo.md`: as 3 marcas, paleta, materiais, composição 9:16.
- `references/movimento.md`: passos, fases, tempos medidos e roteiro-tipo.
- `references/receitas.md`: como fazer cada peça com a biblioteca.
- `references/audio.md`: trilha e cues.
- `scripts/setup.py`: cria o projeto (motor + libs + exemplo + ferramentas).
