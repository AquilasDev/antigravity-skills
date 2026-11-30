---
name: video-colagem-parallax
description: "Cria vídeos de colagem com parallax 2.5D, fotos com borda de adesivo, gravuras, mapas e papel rasgado. Use para visuais documentais, scrapbook ou referências no estilo Vox."
---

# Vídeo de colagem + parallax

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


O visual vem de dois movimentos que contrastam:

- **O que chega é stop-motion.** As peças batem na mesa em 4 quadros (`steps(4)`), o título e a letra à mão se escrevem aos saltos, e a etiqueta treme a 12 quadros por segundo.
- **O que flutua é liso.** A câmera faz um empurrão lento e contínuo, e cada camada anda numa velocidade proporcional à profundidade dela. O fundo quase não se mexe e as folhas da frente passam rápido e desfocadas.

Os materiais são de papel de verdade: foto com contorno branco de adesivo, papel rasgado, fita crepe, gravura do séc. XIX, halftone e grão. A tinta é vermelha e branca, feita à mão.

Veja `assets/exemplo.mp4` para calibrar o olhar. O código dele está em `assets/projeto/videos/exemplo-mico/index.html` e é o ponto de partida de todo vídeo novo.

## Preparar o projeto (uma vez por pasta)

```bash
python3 "<skill>/scripts/projeto.py" "<pasta-do-projeto>" --sem-instalar
```

No PowerShell: `py -3 "<skill>/scripts/projeto.py" "<pasta-do-projeto>" --sem-instalar`.
O script completa `lib/`, `videos/`, `audio/` e `tools/` sem substituir os assets
já editados. O motor e as bibliotecas Node ficam em `assets/projeto/` da skill;
`tools/skill-origem.txt` registra essa origem para os renderizadores copiados.
Ele confere Node >= 20, ffmpeg/ffprobe e o Python com as bibliotecas do estilo,
imprimindo `NODE=` e `PYTHON=`. Instale requisitos autorizados com `preparar.py
--instalar`; omitir `--sem-instalar` também permite que `projeto.py` instale as
dependências Node/Chromium ausentes. O recorte com Vision só funciona no macOS;
nos demais sistemas, respeite o fallback ou aviso do recortador deste estilo.

Os comandos seguintes rodam da raiz do projeto. Use o Python retornado em
`PYTHON=` e `tools/renderizar.py` para renderizar; `tools/depurar.py` inspeciona
um instante. Não é necessário copiar o motor nem criar `audio/.venv`.

## Fluxo

### 1. Pauta

Um vídeo de 5 s é **uma prancha** com 1 assunto, 1 título, 1 fato-gancho (a anotação à mão) e 1 etiqueta curta (o "selo"). Liste as peças antes de buscar imagens:

| Peça | O que é | Exemplo do mico |
|---|---|---|
| fundo | foto ampla do ambiente | Mata Atlântica |
| cartão | mapa, documento ou foto antiga presa com fita | mapa da área original |
| ilustração | gravura ou desenho antigo, recortado | gravura séc. XIX |
| herói | a foto principal, recortada, maior peça da tela | o mico |
| textos | número da série, título, etiqueta, anotação com seta ou círculo | "só no Brasil" |

Para temas com vários itens ("5 raças de cachorro"), faça uma prancha por item. Veja "Vídeos mais longos" em `references/estilo.md`.

### 2. Imagens com crédito

```bash
"$PY" tools/commons.py buscar "Golden retriever" --n 16
```

Isso lista os resultados e gera `previews/commons.jpg`. **Abra a folha de contato e escolha olhando.** Depois baixe:

```bash
"$PY" tools/commons.py baixar 3 videos/<nome>/img/heroi.jpg
```

O download grava a peça em `img/creditos.json`.

O que dá certo:

- **Herói:** o bicho inteiro no quadro, fundo simples e contrastado, de corpo inteiro ou 3/4, sem nada na frente. Uma foto boa vale mais que um recorte consertado.
- **Gravuras de domínio público:** busque em inglês ou latim, por exemplo `"<nome científico> engraving"`, `"<raça> illustration 19th century"`, `Brehms Tierleben`, `Meyers Konversations-Lexikon`, `Iconographia Zoologica`.
- **Mapas:** NASA e mapas antigos costumam ser de domínio público.
- **Licenças:** CC BY e CC BY-SA **exigem crédito no vídeo**. O script recusa NC e ND. Monte o rodapé com `tools/commons.py creditos videos/<nome>/img`.

### 3. Recortes

```bash
"$PY" tools/recortar.py videos/<nome>/img/heroi.jpg videos/<nome>/img/heroi_cut.png
```

O script corta pelo objeto, endurece a borda (para o contorno de adesivo não fazer halo) e salva uma prova sobre fundo verde em `previews/recorte-*.jpg`. **Abra a prova.**

- O Vision perde partes finas (rabo, bigode, antena, pata fina).
- Com dois bichos na foto ele recorta os dois. Use `--caixa x0,y0,x1,y1` (frações de 0 a 1) para recortar a foto antes.

Mapas e cartões não se recortam: corte o retângulo que interessa com PIL e emoldure com papel no HTML.

### 4. Montar a prancha

```bash
cp -R videos/exemplo-mico videos/<nn-nome>
```

Troque as imagens, os textos, as posições e as rotações. Antes de posicionar, leia `references/estilo.md`: ele traz a tabela de profundidade das camadas, a câmera, os tempos, os materiais em CSS e a composição 9:16. Mantenha a estrutura `.ly` + `DEPTH` + `cam`, porque é ela que faz o parallax.

### 5. Preview e iteração

```bash
"$PY" tools/renderizar.py <nome> --preview=12          # folha com 12 quadros → previews/<nome>.jpg
"$PY" tools/renderizar.py <nome> --at=0.4,1.2,2.6,4.8  # instantes específicos → previews/<nome>/NN.jpg
```

Abra a folha e corrija até cada quadro ser uma composição boa:

- nada importante cortado pela borda;
- as peças se sobrepõem um pouco (é colagem, não grade);
- o título fica legível sobre o papel;
- o herói é a maior peça;
- o último segundo fica parado e completo, para quem pausar.

Para inspecionar o estado da página num instante: `"$PY" tools/depurar.py <nome> 2.5 "getComputedStyle(K.$('#tg')).opacity"`.

### 6. Som e render final

```bash
"$PY" audio/synth.py <nome>   # trilha + efeitos a partir de videos/<nome>/cues.json
"$PY" tools/renderizar.py <nome>                          # out/<nome>.mp4 (junta audio/<nome>.wav sozinho)
```

O `cues.json` é escrito a cada preview ou render, então rode um preview **antes** do synth. Os tipos de cue, os estilos de trilha e a narração opcional estão em `references/audio.md`.

Para conferir o mp4 pronto, extraia 2 ou 3 quadros com ffmpeg e olhe antes de entregar.

## Regras do motor (o render pula para qualquer instante t)

- **Tudo é função do tempo.** Animação vai na timeline `TL` (GSAP pausada) ou em `onTick(t => ...)`. Não use transição ou animação CSS, `setTimeout`, `requestAnimationFrame` nem `Math.random()`; use `K.rng(seed)`. Se não for assim, o quadro renderizado não bate com o instante.
- **Elemento que começa escondido** entra com `TL.fromTo(..., {opacity:0}, {opacity:1, immediateRender:true})`. Um `from()` depois de `gsap.set(autoAlpha:0)` anima de 0 para 0 e o elemento nunca aparece. O `slap()` do exemplo já faz certo.
- **DrawSVG** só funciona em `path`, `line`, `circle` e similares. Não funciona em `<text>` nem em traço tracejado. Texto se revela com `clipPath` (o wipe em `steps()` do exemplo, ou `K.wipe`).
- **Fontes locais** estão em `lib/fonts.css`: Playfair Display, Libre Caslon Text, Caveat, JetBrains Mono, Inter Tight, Archivo e Special Elite. Para outra fonte, baixe o woff2 em `lib/fonts/` e declare o `@font-face`. O render espera `document.fonts`.
- **Imagem pesada deixa o render lento.** Recortes podem ter até ~2× a largura em que aparecem e o fundo até ~1700 px.
- **Cue de som** vai junto da animação: `cue('paper', t)`. O tempo do som é o tempo do movimento.

## Formatos

O padrão é `VIDEO={w:1080,h:1920,fps:60,dur:5,...}`. Para 16:9 ou 1:1, mude `w` e `h` e **recomponha**: reposicione as peças em vez de escalar. A colagem depende de onde cada peça sangra a borda.

## Arquivos

- `scripts/projeto.py`: cria ou completa um projeto.
- `scripts/commons.py`: busca, baixa e anota os créditos do Wikimedia Commons.
- `scripts/recortar.py` e `scripts/cutout.swift`: recorte com Vision, corte pela caixa e prova.
- `assets/projeto/`: o motor (`render.mjs`, `dbg.mjs`, `lib/`, `audio/synth.py`, `audio/narrate.py`) e o exemplo `videos/exemplo-mico/`.
- `assets/exemplo.mp4`: o resultado de referência.
- `references/estilo.md`: a gramática visual. **Leia antes de montar.**
- `references/audio.md`: cues, trilha e narração.
