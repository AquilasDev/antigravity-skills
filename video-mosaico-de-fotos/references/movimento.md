# Movimento e ritmo

## Medido na referência (10 s, 30 qps)

- O padrão de blocos muda a cada **3 quadros** quase sempre, às vezes 2 ou 4. Em `MO.passos`, `quadros: [2,3,3,3,3,3,4]` sorteia isso.
- Sem easing: um bloco existe ou não existe. Cerca de 40% sobrevive 2–3 passos (`vida: [1,1,1,2,2,3]`); o resto troca a cada passo.
- Há 3–12 blocos visíveis ao mesmo tempo, quase todos sobre a copa. Os blocos vão de 1×1 a 8×4 células, com faixas largas comuns (ex.: 7×3).
- A versão de base (o quadro inteiro por baixo) troca em 2,0 · 2,4 · 3,0 · 3,5 · 5,7 · 6,6 · 8,5 s e alterna a cada 0,2–0,4 s nos últimos 1,5 s.
- **Clímax:** nos últimos ~0,4 s o negativo de tinta cobre a copa inteira, e o vídeo termina seco.
- A câmera fica praticamente parada. As nuvens andam devagar (aqui: o céu desliza 90 px ao longo do vídeo, em degraus do passo).

## Roteiro-tipo (7 s, proporcional à referência)

| fase | t (s) | base | n blocos | pesos principais | extra |
|---|---|---|---|---|---|
| 1 respiro | 0–1,42 | estado A | 5–9 | estado B, barras, céu claro, iridescente | rótulo "01" |
| 2 | 1,42–2,47 | estado B | 6–11 | estado A, barras, tinta, iridescente | rótulo "02", glitch no rótulo |
| 3 | 2,47–4,0 | estado C | 5–10 | B, A, tinta, barras, iridescente | rótulo "03", chão troca em 3,2 |
| 4 escuro | 4,0–4,64 | C com céu escuro | 3–6 + bloco fixo 6×4 de tinta | tinta, smear | título acende em 6 passos |
| 5 | 4,64–5,97 | C | 7–12 | mistura de tudo | subtítulo |
| 6 rápido | 5,97–6,53 | alterna a cada 2 passos | 10–15 | tinta, barras, smear, iridescente | riser |
| 7 clímax | 6,53–7,0 | C | tinta 12×13 + 2–4 pequenos | — | boom |

Para outra duração, multiplique os tempos pela razão (`dur/7`) e mantenha os pesos.

## Texto

- **Acende célula a célula:** cada célula do ladrilho liga num passo sorteado entre `i0` e `i0+n` (`MO.agendar`). Metade das células passa 1–2 passos mostrando barras ou iridescente antes do texto.
- **Troca de rótulo:** o texto muda no passo da troca de base, e nos 2 passos seguintes as células alternadas glitcham (`MO.mostrarLad(lad, i, forcar)`).
- Nada entra com fade nem desliza.
