// mosaico.js — estilo "mosaico de fotos": a MESMA foto em várias versões alinhadas (estações, negativo de tinta,
// iridescente, código de barras, céu estourado), trocadas por blocos retangulares de uma grade a ~10 qps.
// Troca SECA: nada desliza, nada tem easing — o mosaico pisca. Tudo é função de t (o render pula para qualquer instante).
//
// Uso (ver videos/exemplo-*/index.html):
//   await MO.carregar({ ceu_azul:'img/ceu_azul.jpg', original:'img/original.png', ... })
//   const P = MO.palco(K.$('#stage'))                       // canvas + faixas pretas + vinheta + grão
//   const ts = MO.passos(VIDEO.dur)                         // inícios dos passos (2–4 quadros cada, média 3)
//   const B = MO.gerar(ts, FASES, { grade: 90 })            // blocos de todos os passos (determinístico)
//   MO.rodar(P, ts, B, { looks: LOOKS, base: t => 'flor' }) // desenha a cada quadro
(function () {
  const MO = (window.MO = {});
  const W = () => VIDEO.w, H = () => VIDEO.h;

  // ── imagens ────────────────────────────────────────────────────────────────
  MO.img = {};
  MO.carregar = mapa => Promise.all(Object.entries(mapa).map(([k, src]) => new Promise((ok, erro) => {
    const im = new Image(); im.onload = () => { MO.img[k] = im; ok(im); }; im.onerror = () => erro(new Error('imagem não carregou: ' + src)); im.src = src;
  })));
  // recorta uma imagem pela silhueta (alfa de outra imagem) → canvas do tamanho do quadro
  MO.mascarar = (img, mascara, o = {}) => {
    const c = document.createElement('canvas'); c.width = W(); c.height = H(); const x = c.getContext('2d');
    x.drawImage(mascara, 0, 0, W(), H()); x.globalCompositeOperation = 'source-in';
    x.drawImage(img, o.x || 0, o.y || 0, o.w || W(), o.h || H()); return c;
  };

  // ── palco: canvas + acabamento ────────────────────────────────────────────
  // faixa: altura das faixas pretas (a referência tem ~4% da altura); grao: opacidade do grão
  MO.palco = (stage, o = {}) => {
    const faixa = o.faixa ?? Math.round(H() * .04);
    const cam = K.html(stage, `<div class="mo-cam" style="position:absolute;inset:0;transform-origin:50% 42%"></div>`);
    const c = document.createElement('canvas'); c.width = W(); c.height = H(); c.className = 'layer'; cam.appendChild(c);
    const fx = K.html(stage, `<div class="mo-fx" style="position:absolute;inset:0;pointer-events:none"></div>`);
    K.html(stage, `<div class="mo-vinheta" style="position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse 80% 70% at 50% 45%,transparent 55%,rgba(5,8,20,${o.vinheta ?? .35}) 100%)"></div>`);
    if ((o.grao ?? .1) > 0) K.grain(stage, { opacity: o.grao ?? .1, blend: 'overlay' });
    const sup = K.html(stage, `<div class="mo-faixa" style="position:absolute;left:0;right:0;top:0;height:${faixa}px;background:#000"></div>`);
    const inf = K.html(stage, `<div class="mo-faixa" style="position:absolute;left:0;right:0;bottom:0;height:${faixa}px;background:#000"></div>`);
    return { stage, cam, canvas: c, ctx: c.getContext('2d'), fx, faixa, sup, inf };
  };

  // ── passos irregulares (troca seca a ~10 qps) ─────────────────────────────
  // quadros: durações possíveis de cada passo, em quadros do vídeo (a referência: quase sempre 3 a 30 qps)
  MO.passos = (dur, o = {}) => {
    const r = K.rng(o.seed ?? 11), fps = VIDEO.fps, q = o.quadros ?? [2, 3, 3, 3, 3, 3, 4]; const ts = [0]; let f = 0;
    while (f < dur * fps) { f += q[Math.floor(r() * q.length)]; ts.push(f / fps); }
    return ts;
  };
  MO.passoEm = (ts, t) => { let lo = 0, hi = ts.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (ts[m] <= t + 1e-6) lo = m; else hi = m - 1; } return lo; };

  // ── gerador de blocos ─────────────────────────────────────────────────────
  // fases: [{ de, ate, n:[min,max], pesos:{look:peso}, areas:[{x0,y0,x1,y1,p}], w:[células...], h:[células...],
  //           vida:[passos...], fixos:(i,t,r)=>[{gx,gy,w,h,look}] }]
  // Cada bloco é um retângulo na grade (lado = grade px) mostrando um "look". Alguns sobrevivem 2–3 passos.
  MO.gerar = (ts, fases, o = {}) => {
    const G = o.grade ?? 90, oy = o.oy ?? 0, r = K.rng(o.seed ?? 5), out = []; let vivos = [];
    const escolhe = pesos => { const e = Object.entries(pesos); const s = e.reduce((a, [, p]) => a + p, 0); let v = r() * s; for (const [k, p] of e) { if ((v -= p) <= 0) return k; } return e[0][0]; };
    const pega = arr => arr[Math.floor(r() * arr.length)];
    const AREA = [{ x0: 0, y0: 0, x1: W(), y1: H(), p: 1 }];
    for (let i = 0; i < ts.length; i++) {
      const t = ts[i], F = fases.find(f => t >= f.de && t < f.ate) || fases[fases.length - 1];
      vivos = vivos.filter(b => b.fim > i && !F.limpa);
      const n = Math.round(K.lerp(F.n[0], F.n[1], r()));
      while (vivos.length < n) {
        const ar = (() => { const A = F.areas || AREA; const s = A.reduce((a, x) => a + (x.p ?? 1), 0); let v = r() * s; for (const x of A) { if ((v -= x.p ?? 1) <= 0) return x; } return A[0]; })();
        const w = pega(F.w || [1, 2, 2, 3, 3, 4, 5, 6]), h = pega(F.h || [1, 1, 2, 2, 3, 4]);
        const cx = K.lerp(ar.x0, ar.x1, r()), cy = K.lerp(ar.y0, ar.y1, r());
        const gx = Math.round(cx / G - w / 2), gy = Math.round((cy - oy) / G - h / 2);
        vivos.push({ x: gx * G, y: gy * G + oy, w: w * G, h: h * G, look: escolhe(F.pesos), fim: i + pega(F.vida || [1, 1, 1, 2, 2, 3]), sem: Math.floor(r() * 1e6) });
      }
      const fixos = F.fixos ? F.fixos(i, t, r).map(b => Object.assign({ sem: i, fim: i + 1 }, b, { x: b.gx * G, y: b.gy * G + oy, w: b.w * G, h: b.h * G })) : [];
      // embaralha a ordem de desenho (quem fica por cima muda a cada passo)
      const lista = vivos.slice().sort(() => r() - .5).concat(fixos);
      out.push(lista);
    }
    return out;
  };

  // ── desenho de um look num retângulo ──────────────────────────────────────
  // look = { ceu, arvore, arvoreA, fx, fxA, chao, fxDx, fxDy } — campos ausentes herdam da base.
  // fx pode ser nome de imagem ou função (bloco, i) => nome. Ordem: céu → árvore → fx → chão (o capim cobre o pé).
  MO.opts = { ceu: { x0: -110, x1: -20, y: 40 }, chaoY: 1400 };
  MO.desenhar = (ctx, look, base, rect, t, i) => {
    const L = Object.assign({}, base, look), I = MO.img, O = MO.opts;
    ctx.save(); ctx.beginPath(); ctx.rect(rect.x, rect.y, rect.w, rect.h); ctx.clip();
    if (L.solido) { ctx.fillStyle = L.solido; ctx.fillRect(rect.x, rect.y, rect.w, rect.h); }
    if (L.ceu && I[L.ceu]) ctx.drawImage(I[L.ceu], K.lerp(O.ceu.x0, O.ceu.x1, t / VIDEO.dur), O.ceu.y);
    if (L.arvore && I[L.arvore]) { ctx.globalAlpha = L.arvoreA ?? 1; ctx.drawImage(I[L.arvore], 0, 0); ctx.globalAlpha = 1; }
    if (look.fx) {
      const nome = typeof look.fx === 'function' ? look.fx(rect, i) : look.fx; const im = I[nome] || MO.cv[nome];
      if (im) { ctx.globalAlpha = look.fxA ?? 1; ctx.drawImage(im, look.fxDx ?? 0, look.fxDy ?? 0); ctx.globalAlpha = 1; }
    }
    if (L.chao && I[L.chao] && rect.y + rect.h > O.chaoY) ctx.drawImage(I[L.chao], 0, O.chaoY);
    ctx.restore();
  };
  MO.cv = {}; // canvases prontos (ex.: iridescente recortado pela silhueta)

  // ── laço principal ────────────────────────────────────────────────────────
  // o.looks: {nome: look}; o.base: (t, i) => nome do look de base; o.camera: t => escala (empurrão lento)
  MO.rodar = (P, ts, blocos, o) => {
    onTick(t => {
      const i = MO.passoEm(ts, t), tq = ts[i]; // tempo "congelado" no passo (o céu anda em degraus, como na referência)
      const base = o.looks[o.base(t, i)], ctx = P.ctx;
      ctx.clearRect(0, 0, W(), H());
      MO.desenhar(ctx, {}, base, { x: 0, y: 0, w: W(), h: H() }, tq, i);
      for (const b of blocos[i]) { const lk = o.looks[b.look]; if (lk) MO.desenhar(ctx, lk, base, b, tq, i); }
      if (o.depois) o.depois(ctx, t, i, tq);
      if (o.camera) P.cam.style.transform = `scale(${o.camera(t)})`;
    });
  };

  // ── ladrilhos de texto (o texto mora em células da grade e aparece bloco a bloco) ──
  // MO.ladrilho(pai, { gx, gy, cols, rows, grade, html, fundo, cor, oy }) → { el, cells, mostrar(i, ts) }
  // Cada célula é uma janela (overflow:hidden) para o mesmo texto: ligar/desligar células = revelar em mosaico.
  MO.ladrilho = (pai, o) => {
    const G = o.grade ?? 90, oy = o.oy ?? 0;
    const el = K.html(pai, `<div class="mo-lad" style="position:absolute;left:${o.gx * G}px;top:${o.gy * G + oy}px;width:${o.cols * G}px;height:${o.rows * G}px"></div>`);
    const cells = [];
    for (let r = 0; r < o.rows; r++) for (let c = 0; c < o.cols; c++) {
      const cell = K.html(el, `<div style="position:absolute;left:${c * G}px;top:${r * G}px;width:${G}px;height:${G}px;overflow:hidden;background:${o.fundo ?? '#000'};display:none">
        <div class="mo-txt" style="position:absolute;left:${-c * G}px;top:${-r * G}px;width:${o.cols * G}px;height:${o.rows * G}px;color:${o.cor ?? '#fff'}">${o.html}</div>
        <div class="mo-gl" style="position:absolute;inset:0;display:none"></div></div>`);
      cells.push({ el: cell, txt: cell.querySelector('.mo-txt'), gl: cell.querySelector('.mo-gl'), c, r });
    }
    return { el, cells, G, html: h => cells.forEach(c => (c.txt.innerHTML = h)) };
  };
  // agenda: cada célula acende num passo entre [i0, i0+n) e pode "glitchar" 1–2 passos (barras/iridescente) antes de firmar.
  // sai entre [iSai, iSai+nSai) se iSai for dado.
  MO.agendar = (lad, o) => {
    const r = K.rng(o.seed ?? 21);
    lad.cells.forEach(c => {
      c.on = o.i0 + Math.floor(r() * (o.n ?? 5)); c.gl1 = c.on + (r() < (o.glitch ?? .5) ? 1 + Math.floor(r() * 2) : 0);
      c.tipo = r() < .5 ? 'barras' : 'iri'; c.off = o.iSai != null ? o.iSai + Math.floor(r() * (o.nSai ?? 3)) : 1e9; c.dx = Math.floor(r() * 800); c.dy = Math.floor(r() * 1500);
    });
    return lad;
  };
  MO.estilosGlitch = {
    barras: 'background:#050507 repeating-linear-gradient(90deg,rgba(235,236,240,.92) 0 2px,transparent 2px 9px);-webkit-mask:repeating-linear-gradient(0deg,#000 0 4px,rgba(0,0,0,.25) 4px 7px)',
    iri: d => `background:url(${MO.img.iri ? MO.img.iri.src : ''}) ${-d.dx}px ${-d.dy}px/1080px 1920px`,
  };
  // forcar(c, i) → true liga o glitch daquela célula naquele passo (ex.: na troca do texto)
  MO.mostrarLad = (lad, i, forcar) => lad.cells.forEach(c => {
    const vis = i >= c.on && i < c.off; c.el.style.display = vis ? 'block' : 'none';
    if (!vis) return;
    const gl = i < c.gl1 || !!(forcar && forcar(c, i)); c.gl.style.display = gl ? 'block' : 'none'; c.txt.style.visibility = gl ? 'hidden' : 'visible';
    if (gl && c.glFeito !== c.tipo) { const s = MO.estilosGlitch[c.tipo]; c.gl.style.cssText = 'position:absolute;inset:0;' + (typeof s === 'function' ? s(c) : s); c.glFeito = c.tipo; }
  });

  // ── som: helpers para marcar cues no ritmo do mosaico ────────────────────
  // estalo baixinho em parte dos passos (textura de "dados"); glitch nas trocas de base
  MO.somPassos = (ts, de, ate, o = {}) => {
    const r = K.rng(o.seed ?? 9);
    ts.forEach((t, i) => { if (t >= de && t < ate && r() < (o.prob ?? .45)) cue(o.tipo ?? 'focus_tick', t, { gain: o.gain ?? -4, pan: (r() - .5) * 1.2 }); });
  };
})();
