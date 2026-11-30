---
name: video-texto-grifado
description: "Cria vídeos de texto serifado sobre papel claro, escrito palavra a palavra com destaques animados. Use para referências de parágrafos grifados e motion tipográfico nesse estilo."
---

# Vídeo em texto grifado

## Preparação e comandos por sistema

`<skill>` é a pasta deste arquivo. Use Python 3.10 ou mais novo: no Windows,
prefira `py -3` ou `python`; em macOS/Linux, `python3`. Verifique o interpretador
disponível, sem presumir que `python3` abre a Microsoft Store.

1. Confira os requisitos com `python3 "<skill>/scripts/preparar.py"` (0 = pronto;
   3 = faltam requisitos). Esse modo somente lê; não instala nem grava estado.
2. Quando a instalação estiver autorizada, execute o mesmo comando com `--instalar`.
   Ele mantém a raiz da instalação atual, instala requisitos e grava o ambiente em
   `~/.skills/ambiente.json`. Um pacote avulso usa `~/.gemini/config/skills`.
3. Use o interpretador impresso em `PYTHON=` nos próximos comandos. Para escolher
   outra raiz de skills, defina `SKILLS_DIR`; os overrides
   `ANTIGRAVITY_SKILLS_DIR` e `CLAUDE_SKILLS_DIR` continuam aceitos.

Os blocos `bash` abaixo usam sintaxe POSIX. No PowerShell, substitua `python3`
por `py -3`; para um executável salvo em variável, use `& $PY caminho/script.py`.
Em POSIX, use `"$PY" caminho/script.py`. `$PY`, `$P` e `$PYTHON`, quando usados
como interpretador nos exemplos, representam o caminho retornado em `PYTHON=`;
configure a variável antes. Use aspas nos caminhos reais com espaços. Substitua
os marcadores `<...>` por valores reais; não os digite literalmente no terminal.
Não execute `export`, `source`, heredocs, `cp`, `mkdir -p` ou encadeamentos `&&`
como se fossem PowerShell: adapte-os ao shell, preservando argumentos e ordem.
Para venv próprio: POSIX usa `bin/python`; Windows usa `Scripts/python.exe`.

Três marcas, juntas, fazem o estilo:

1. **Parágrafo serifado escrito palavra a palavra.** Lora Bold #363636 sobre papel #fcfcfc, centralizado. Cada palavra surge já opaca ~0,8 em abaixo da linha e sobe em 0,25 s; a câmera persegue o centro do que já foi escrito, com atraso, e depois empurra devagar (≈1 %/s). É a voz de quem lê junto.
2. **Marca-texto que sangra da borda da tela.** A barra amarela #f9ce80 não começa na palavra: começa *fora da tela, à esquerda*, e cresce devagar por trás da primeira frase. No fim, um **bloco vermelho #dd687a** cresce sobre a frase-chave e o texto coberto fica branco — o único "golpe" do vídeo.
3. **Abertura de colagem editorial que vira o texto.** Recorte de foto P&B com contorno amarelo liso, retícula de bolinhas cinza, título com sublinhado de pincel e um rótulo em escada com grifo. O grifo do rótulo está na *mesma altura* do 1º verso: no chicote horizontal ele é arrastado, gruda na borda e se estica sobre o parágrafo.

Quase nada mais se mexe. Tudo anima a **12 qps** (quadros repetidos aos pares), como na referência.

Veja `assets/exemplo.mp4` (8 s, "Literatura de cordel — o folheto que conta histórias na feira"). O código está em `assets/projeto/videos/exemplo-cordel/index.html` e é o ponto de partida de todo vídeo novo.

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

1. **Texto primeiro.** Um título curto (≤ 22 caracteres), um rótulo de 2 linhas curtas (a 2ª é a grifada) e um parágrafo de **4–7 linhas de 18–27 caracteres** (uma linha por item; em 9:16 cada linha é um verso ou um pedaço de frase). Marque qual linha leva o amarelo (a 1ª) e qual trecho leva o vermelho (o fim, a frase-chave). Não invente números nem fatos.
2. **Foto da abertura** (ver `references/receitas.md`, "Fotos"): `tools/commons.py buscar` → `baixar` → `tools/grifado.py recorte` (P&B + contorno amarelo, `--sangra` nas bordas que vazam da tela) → `tools/grifado.py papel`.
3. **Montar:** `cp -R videos/exemplo-cordel videos/<nn-nome>` e troque textos, foto e posições mantendo a tabela `T` (`references/movimento.md`). Regra de ouro: **a linha grifada do rótulo e a 1ª linha do parágrafo têm a mesma faixa vertical** (mesmo `fs`, mesma entrelinha, mesmo `y`).
4. **Preview:** `$P tools/render.py <nn> --at=0.1,0.6,1.1,1.3,1.9,3.6,5.7,7.5` → `previews/<nn-nome>/` e corrija.
5. **Som e render:** `$P tools/render.py <nn> --at=1` (grava `cues.json`), `$P audio/synth.py <nn>`, `$P tools/render.py <nn>` → `out/<nn-nome>.mp4` (ver `references/audio.md`).
6. **Conferir:** `ffprobe` (1080×1920, duração, uma faixa de áudio), folha a 8 qps (`ffmpeg -i out/x.mp4 -vf "fps=8,scale=216:384,tile=8x8" -frames:v 1 folha.jpg`), texto legível no celular, crédito da foto no rodapé quando a licença pedir.

## Regras do motor

- Tudo é função do tempo: o vídeo inteiro roda num `onTick(t => …)` com `t = GR.q(t)`; nada de animação CSS, `setTimeout`, `requestAnimationFrame` ou `Math.random()` (use `K.rng`/`K.noise`).
- `GR.titulo`, `GR.rotulo`, `GR.paragrafo`, `GR.marca` e `GR.destaque` **medem texto**: chame-os dentro de `window.SETUP` (as fontes já carregaram).
- Um plano só: abertura e parágrafo moram no mesmo `GR.mundo` (a abertura em x 0–1080, o parágrafo à direita, `X_T ≈ 1900`); quem anda é a câmera (`GR.aplicar`).
- Fonte: só Lora (já em `lib/fonts.css`). Outra fonte = baixe o woff2 OFL para `lib/fonts/` e declare o `@font-face`.

## Armadilhas do estilo

- **Grifo que não "passa" do rótulo para o texto.** Se o rótulo e a 1ª linha estiverem em alturas diferentes, a barra pula. Calcule: `cy` do parágrafo = centro da linha grifada do rótulo + (nLinhas−1)/2 × entrelinha.
- **Barra atravessando a abertura inteira.** Acontece quando o chicote atrasa e o verso começa a ser grifado com a câmera ainda na abertura. O grifo do verso (`b0`) começa depois que o chicote acaba.
- **Câmera que não "lê".** Com linhas curtas a câmera centraliza cada linha e fica parada; `GR.seguir(P, {cursor:.25})` puxa um pouco para a última palavra.
- **Bloco vermelho com texto desalinhado.** A cópia branca clona a linha do parágrafo; não mude `fs`/entrelinha da linha depois do SETUP.
- **Recorte com borda reta flutuando.** A foto tem um corte reto embaixo (e às vezes nos lados): use `--sangra lrb` e posicione a peça vazando 10–15 px da tela.
- **Trilha engolindo o lápis.** O tique por palavra é baixo de propósito; mantenha a trilha `feira` em `gain` −6 e a zabumba leve (ver `references/audio.md`).

## Arquivos

- `assets/projeto/lib/grifado.js` — biblioteca do estilo, global `GR` (API em `references/receitas.md`).
- `scripts/grifado.py` — recorte P&B com contorno de cor liso (Vision + polígonos) e papel-reboco.
- `references/estilo.md` (paleta, tipografia, materiais, composição 9:16) · `movimento.md` (tempos e eases medidos) · `receitas.md` (API e passo a passo) · `audio.md` (trilha e efeitos).
- `scripts/setup.py` · `node.py` · `commons.py` · `recortar.py` + `cutout.swift` · `analisar.py` (para ler uma referência nova e comparar lado a lado).
