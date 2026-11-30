# Áudio

A referência traz uma trilha grave e escura (energia em 20–250 Hz, quase nada acima de 4 kHz) pulsando a ~120 bpm, e quase nenhum efeito destacado. No demo, a trilha fica por baixo e uma textura de estalos acompanha o mosaico.

## Trilha

```js
VIDEO = { …, bpm: 120, music: { style: 'launch', key: 'E', gain: -2 } }
cue('m:intro', 0); cue('m:build', T.seca); cue('m:drop', T.flor); cue('m:main', T.escuro); cue('m:outro', T.climax); cue('m:stop', dur - .2);
```

O `drop` cai na troca para o estado mais importante (no exemplo, as flores). Para um clima mais sombrio, use `style: 'thriller'`.

## Efeitos (nos eventos do mosaico)

| evento | cue |
|---|---|
| cada passo (textura de dados) | `MO.somPassos(ts, 0, dur - .1, { prob: .5, gain: -2 })` → `focus_tick` baixinho, pan aleatório |
| troca de base | `glitch` (d .22–.3) + `cut` ou `hit_soft` + `shutter` (o rótulo troca) |
| estado principal chega | `sparkle` |
| céu escuro / bloco fixo grande | `sub_drop` + `glitch` |
| título acendendo | `type` em cada um dos primeiros 6 passos; `ui_blip` no subtítulo |
| trecho rápido | `glitch` curto (d .1, −7 dB) a cada 2 passos, pan alternado; `riser` 0,3 s antes |
| bloco iridescente novo | `zap` a −9 dB, no máximo um a cada 0,3 s |
| clímax | `boom` + `glitch` (d .4) |

Dois sons iguais a menos de 60 ms viram flam; o `MO.somPassos` sorteia só metade dos passos para evitar isso.

## Fechar

```
$P tools/render.py <nn> --at=1                      # grava cues.json
$P audio/synth.py <nn>     # −14 LUFS / −1,5 dBTP
$P tools/render.py <nn>
```
