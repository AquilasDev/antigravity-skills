# Receitas (com `lib/mosaico.js` e `tools/versoes.py`)

## Sumário
1. Fotos
2. Versões alinhadas (`versoes.py`)
3. Página mínima
4. Looks
5. Fases e blocos
6. Ladrilhos de texto
7. Outros objetos além de árvore

## 1. Fotos

```bash
P=<o PYTHON impresso pelo setup.py>
$P tools/commons.py buscar "Handroanthus albus tree" --n 16 --folha previews/c_arvore.jpg   # olhe a folha antes de escolher
$P tools/commons.py baixar "File:Nome exato.jpg" videos/02-x/src/arvore.jpg --largura 1600    # grava src/creditos.json
$P tools/commons.py creditos videos/02-x/src
```

- **Objeto principal:** inteiro, isolado contra o céu, de preferência em retrato e ocupando a largura. Galhos visíveis dão uma ótima versão "galhos".
- **Céu:** foto de nuvens sem horizonte (cumulus/stratocumulus). Uma segunda foto, de tempestade, dá o céu "chuva".
- **Chãos:** foto rente ao chão (capim, palha, flores caídas). A faixa recebe desfoque forte.
- Só CC0, domínio público, CC BY e CC BY-SA. Crédito na faixa preta de baixo.

## 2. Versões alinhadas

```
$P tools/versoes.py arvore src/arvore.jpg img --escala 1.45 --x 5 --y 56 --folha 28,70 --recolor 100 --corte 1225 --prova
```

- `--escala/--x/--y` posicionam a foto no quadro 1080×1920. A copa deve encher a largura, e o pé do tronco fica atrás do capim (≥ 1530 px). `meta.json` traz a caixa da copa no quadro.
- `--folha h0,h1` é a faixa de matiz da folhagem que vai virar "galhos" (some) e "recolor" (muda de cor). Use amarelo `28,70`, verde `70,160` e rosa/roxo `280,345`.
- `--recolor` é o matiz alvo: verde `100`, ferrugem `20`, rosa `330`.
- `--corte` é o y do horizonte **na foto**; tudo abaixo é ignorado.
- Saem `original.png galhos.png recolor.png tinta.png smear.png barras.png silhueta.png meta.json`, e a prova `previews/versoes.jpg`.

```
$P tools/versoes.py ceu src/ceu.jpg img/ceu --caixa 0,0,.62,.86          # img/ceu_azul.jpg, _claro, _escuro
$P tools/versoes.py ceu src/tempestade.jpg img/chuva --caixa .25,0,.75,.5
$P tools/versoes.py chao src/capim.jpg img/capim.png --caixa 0,.42,1,1 --desfoque 6
$P tools/versoes.py chao src/flores.jpg img/chao_flores.png --caixa 0,.3,1,1 --achatar .55 --desfoque 3.5
$P tools/versoes.py iridescente img/iri.jpg --seed 3 && $P tools/versoes.py iridescente img/iri2.jpg --seed 8
```

Os céus saem com 1200×1560 (folga para deslizar) e os chãos com 1080×470, já com o topo esfumado.

## 3. Página mínima

```html
<script>VIDEO={w:1080,h:1920,fps:30,dur:7,bpm:120,music:{style:'launch',key:'E',gain:-2}}</script>
<script>LIBS=['mosaico.js']</script>
<script src="../../lib/boot.js"></script>
…
<div id="stage"></div>
<script>
const ts = MO.passos(VIDEO.dur, { seed: 11 });          // inícios de cada passo (2–4 quadros)
const B  = MO.gerar(ts, FASES, { grade: 90, seed: 5 }); // blocos de todos os passos
window.SETUP = async () => {
  await MO.carregar({ original: 'img/original.png', ceu_azul: 'img/ceu_azul.jpg', … });
  MO.cv.iriS = MO.mascarar(MO.img.iri, MO.img.silhueta);   // iridescente com a forma da copa
  MO.opts.chaoY = 1470;                                     // topo da faixa de chão
  const P = MO.palco(K.$('#stage'), { faixa: 78, grao: .12, vinheta: .3 });
  MO.rodar(P, ts, B, { looks: LOOKS, base: (t, i) => 'flor', camera: t => 1 + .035 * t / VIDEO.dur });
};
</script>
```

## 4. Looks

Um look diz o que desenhar dentro de um retângulo. Campos ausentes herdam da base:

```js
const LOOKS = {
  flor:    { ceu: 'ceu_azul', arvore: 'original', chao: 'capim_seco' },  // base
  b_seco:  { ceu: 'ceu_claro', arvore: 'galhos', chao: 'capim_seco' },  // estação inteira (céu + objeto + chão)
  b_claro: { ceu: 'ceu_claro', arvore: 'galhos', arvoreA: .4 },          // vidro estourado
  tinta:   { fx: 'tinta' },  smear: { fx: 'smear' },  barras: { fx: 'barras' },
  iri_sil: { fx: (b, i) => (i % 2 ? 'iriS' : 'iriS2') },                  // fx pode ser função (bloco, passo)
  iri_ret: { fx: b => (b.sem % 2 ? 'iri' : 'iri2') },
  solido:  { solido: '#000' },                                            // retângulo chapado
};
```

## 5. Fases e blocos

```js
const COPA = { x0: 40, y0: 260, x1: 1040, y1: 1300, p: 9 };   // onde os blocos caem (p = peso)
const FASES = [
  { de: 0, ate: 1.42, n: [5, 9], areas: [COPA, TRONCO, TUDO], pesos: { b_seco: 3.2, barras: 1.4, iri_ret: 1.1 } },
  { de: 4.0, ate: 4.64, n: [3, 6], areas: [COPA], pesos: { tinta: 2, smear: 1 },
    fixos: (i, t, r) => [{ gx: 2, gy: 4, w: 6, h: 4, look: 'tinta' }] },                  // em CÉLULAS
  { de: 6.53, ate: 99, n: [2, 4], limpa: true, vida: [1], pesos: { b_flor: 2 },
    fixos: () => [{ gx: 0, gy: 2, w: 12, h: 13, look: 'tinta' }] },                       // clímax
];
FASES.forEach(f => { f.w = f.w || [1,2,2,3,3,4,4,5,6,8]; f.h = f.h || [1,1,2,2,3,3,4,5]; });
```

- `n`: quantos blocos vivos por passo. `vida`: por quantos passos cada um sobrevive. `limpa`: mata os sobreviventes ao entrar na fase.
- **Base que alterna** (trecho rápido): `base: (t, i) => ['flor2','seco','verde'][Math.floor(i / 2) % 3]`.
- **Inspecionar:** `$N dbg.mjs <nn-nome> 6.8 "JSON.stringify(B[MO.passoEm(ts,6.8)].map(b=>[b.look,b.x,b.y,b.w,b.h]))"`.

## 6. Ladrilhos de texto

```js
const nome = MO.ladrilho(P.fx, { gx: 1, gy: 17, cols: 10, rows: 2, html: '<div class="nome">ipê-amarelo</div>' });
const sub  = MO.ladrilho(P.fx, { gx: 1, gy: 19, cols: 6, rows: 1, fundo: '#f6c915', cor: '#0b0b0d', html: '<div class="sub">floresce na seca</div>' });
MO.agendar(nome, { i0: MO.passoEm(ts, 4.05), n: 6, glitch: .55, seed: 7 });  // acende em 6 passos
onTick(t => { const i = MO.passoEm(ts, t); MO.mostrarLad(nome, i); MO.mostrarLad(sub, i); });
rot.html('<div class="rot"><b>02</b>SECA</div>');                              // troca o texto do ladrilho
```

O CSS do texto (`.nome`, `.sub`, `.rot`) está no exemplo. Meça a largura no SETUP e reduza o `font-size` se passar das células.

## 7. Outros objetos além de árvore

O `versoes.py arvore` funciona para qualquer objeto escuro e colorido contra céu claro: prédio, estátua, torre, cacto, poste com fios. Para trocar a "estação":

- **Prédio:** `--folha` na cor da fachada. "galhos" mostra só a estrutura escura, "recolor" dá outra cor de pintura.
- **Flor/planta em vaso:** fotografe contra parede lisa e ajuste `ceu` no código (a regra que acha o fundo) se a parede não for azul ou branca.
- **Sem céu atrás** (rosto, objeto em mesa): recorte com `tools/recortar.py` e gere as versões a partir do PNG. Nesse caso, troque `céu` por uma textura de fundo (`tools/texturas.py`).
