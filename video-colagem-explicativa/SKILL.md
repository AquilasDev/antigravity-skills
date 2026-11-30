---
name: video-colagem-explicativa
description: "Cria vídeos explicativos em colagem sobre papel cinza, combinando fotos recortadas, ícones e stop-motion. Use para referências de colagem explicativa com cenas montadas peça a peça."
---

# Vídeo em colagem explicativa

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

1. **Papel cinza reciclado vazio** (#dbdbdb, fibras e pintinhas) como mesa única. Nada de moldura, vinheta ou câmera: o papel só "ferve" de leve (a textura troca de posição a cada 2–12 quadros, com brilho ±1,5%). O vazio é parte do visual; a cena tem respiro.
2. **Três materiais na mesma colagem**: pessoas e veículos em **foto P&B com borda branca grossa**; coisas e lugares em **foto colorida recortada sem borda**; e **ícones vetoriais chapados com grão de papel** (planeta, lixeiras, pinheiros com riscos brancos, sol de raios tracejados, latas com contorno branco), mais **manchas de tinta** (retângulo verde, semicírculo verde-água, quadradinhos amarelo e azul), **grade branca fina** e **círculo tracejado**.
3. **A cena se monta peça a peça em stop-motion de 12 qps**: sobe de baixo passando um pouco do ponto, cresce de um ponto do chão, pipoca em anel um a um, cai e quica. Entre cenas, corte seco ou pan lateral liso.

O texto é pouco: um letreiro Poppins SemiBold verde em caixa-alta + uma linha Poppins Regular escura, no topo, que entra grande e encolhe até o lugar em 3 degraus (como o logo da referência).

Veja `assets/exemplo.mp4` (7,6 s, "A latinha de alumínio — a campeã da reciclagem no Brasil"). O código está em `assets/projeto/videos/exemplo-latinha/index.html` e é o ponto de partida de todo vídeo novo.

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

1. **Roteiro.** 4–6 cenas de 1,3–1,8 s cada, contando um processo (problema → onde vai → quem faz → transformação → resultado). Uma frase curta por cena: letreiro de 2–5 palavras (≤ 22 caracteres cabe em 70 px) + linha de 3–7 palavras. Não invente números; use fatos seguros. Escreva a tabela `T` de tempos antes de desenhar (`references/movimento.md`).
2. **Para cada cena, escolha o tipo** (`references/estilo.md`, "Cenas-tipo"): planeta + anel, cenário de ícones (lixeiras/pinheiros), pessoa P&B diante de semicírculo, foto em mancha com grade, sol + faixa de cidade. Misture os três materiais em cada cena.
3. **Recursos** (`references/receitas.md`):
   - fotos do Commons: `"$PY" tools/commons.py buscar "termo em inglês" --n 12 --folha previews/c.jpg`, olhe a folha, `baixar "File:…" videos/<nn>/img/x.jpg`;
   - recorte: `tools/recortar.py x.jpg x_cut.png` (Vision). Céu de horizonte se tira por cor (receita em `receitas.md`);
   - pessoa: `tools/colagem.py adesivo x_cut.png x_pb.png --largura <px na tela>` (P&B + borda branca);
   - foto em mancha: `tools/colagem.py pb x_cut.png x_pb.png --largura 820` (P&B sem borda, base desbotando);
   - lugar/coisa colorida: `tools/colagem.py tamanho x_cut.png x_s.png --largura <px>`;
   - papel: `tools/colagem.py papel videos/<nn>/img/papel.jpg`;
   - planeta: `tools/globo.py videos/<nn>/img/globo.json --lon -50 --lat -8 --destaque brasil`.
4. **Montar:** `cp -R videos/exemplo-latinha videos/<nn-nome>` e troque fotos, textos e peças mantendo a gramática.
5. **Preview:** `"$PY" tools/renderizar.py <nn> --at=0.5,1.4,2.2,3.5,5,7` (ou `--preview=12`) → `previews/<nn-nome>*` e corrija.
6. **Som e render:** `"$PY" tools/renderizar.py <nn> --at=1` (grava `cues.json`), `"$PY" audio/synth.py <nn>`, `"$PY" tools/renderizar.py <nn>` → `out/<nn-nome>.mp4` (ver `references/audio.md`).
7. **Conferir:** `ffprobe` (1080×1920, duração, uma faixa de áudio), folha a 8 qps do mp4 (`ffmpeg -i out/x.mp4 -vf "fps=8,scale=216:384,tile=10x7" -frames:v 1 previews/f8.jpg`), letreiro legível no celular, crédito das fotos no rodapé quando a licença pedir.

## Regras do motor

- Tudo é função do tempo (`onTick(t => …)` ou `TL`); nada de animação CSS, `setTimeout` ou `Math.random()` (use `K.rng`).
- Use os movimentos de `CE` (`sobe`, `cresce`, `pipoca`, `pousa`, `cai`, `pan`, `traca`): eles já quantizam o tempo em 12 qps e marcam o som. Movimento liso só no pan e nas rotações lentas (anel, raios do sol).
- `.ce-peca` nasce escondida (`visibility:hidden`). Peça que não tem entrada animada precisa de `gsap.set(el, {autoAlpha: 1})`. Grupo que contém peças precisa de `visibility:visible` no `css`, senão os filhos herdam o escondido (o `autoAlpha` do GSAP põe `visibility: inherit`).
- `mix-blend-mode` vai na `.ce-peca` (que cria o contexto de empilhamento), não no filho, senão não mistura com a foto de baixo.
- Peça que cai deve **surgir abaixo do letreiro** (`dist` de −600 a −800), não do topo da tela: em degraus de 12 qps ela fica parada atrás das letras.
- Cada cena é um `.cena` com `display` controlado por `CE.cenas({...})`; no pan, as duas cenas ficam visíveis juntas.

## Arquivos

- `assets/projeto/lib/colagem.js` — a biblioteca do estilo (API em `references/receitas.md`).
- `assets/projeto/audio/synth.py` — trilha `explainer` e efeitos `lata` e `fogo`, além dos padrões.
- `scripts/colagem.py` (papel, adesivo, pb, tamanho) · `scripts/globo.py` + `scripts/ne/` (Natural Earth) · `commons.py` · `recortar.py` + `cutout.swift` · `analisar.py` (ler e comparar com uma referência).
- `references/estilo.md` · `movimento.md` · `receitas.md` · `audio.md`.
