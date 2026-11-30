#!/usr/bin/env python3
"""Gera as VERSÕES ALINHADAS de uma foto para o estilo mosaico-de-fotos.

Todas as saídas têm o tamanho do quadro (ex.: 1080×1920) e o objeto na MESMA posição, para que o mosaico
possa trocar blocos entre versões sem o tronco "pular".

uso (da raiz do projeto):
  $P tools/versoes.py arvore foto.jpg|recorte.png videos/01-x/img --escala 1.2 --x 97 --y 62 \
        [--quadro 1080x1920] [--folha 28,70] [--recolor 100] [--corte 1300] [--prova]
      → original.png  (árvore recortada por cor: folhas/flores + galhos, fundo transparente)
        galhos.png    (só galhos: as folhas/flores da faixa --folha somem → versão "seca/inverno")
        recolor.png   (folhas/flores recoloridas para o matiz --recolor → outra estação)
        tinta.png     (negativo de tinta: mancha preta com contorno ondulado + galhos brancos + pontos de cor)
        smear.png     (o negativo esticado na horizontal, para blocos de glitch)
        barras.png    (silhueta pixelada preta com colunas verticais de pontos brancos)
        silhueta.png  (máscara da copa dilatada, branca — serve para recortar o iridescente)
        meta.json     (caixa da árvore no quadro)
      --folha h0,h1: faixa de matiz (graus) das folhas/flores a separar dos galhos (amarelo 28,70; verde 70,160)
      --corte y: ignora tudo abaixo desta linha da FOTO (chão); o capim do vídeo cobre o pé do tronco.
  $P tools/versoes.py iridescente videos/01-x/img/iri.jpg [--w 1080 --h 1920 --seed 3]
      → filme holográfico (creme-rosa com ciano, magenta, amarelo e roxo)
  $P tools/versoes.py ceu foto.jpg videos/01-x/img/ceu [--w 1200 --h 1560 --caixa x0,y0,x1,y1]
      → <saida>_azul.jpg (lilás-azulado da referência), _claro.jpg (estourado), _escuro.jpg (azul profundo)
  $P tools/versoes.py chao foto.jpg videos/01-x/img/capim.png [--w 1080 --h 460 \
        --caixa x0,y0,x1,y1 --desfoque 5 --achatar 1 --tom frio]
      → faixa de primeiro plano desfocada, com o topo esfumado em alfa (vai na base do quadro)

As cores seguem a gradação da referência: azul-lilás frio, pretos esmagados, contraste alto.
"""
import argparse, json, os
import numpy as np
from PIL import Image, ImageFilter
import sys
try:
    from scipy import ndimage as nd
except ModuleNotFoundError:  # sem scipy esta skill nao desenha; avisa como as irmas, sem traceback
    print("Falta: Python 3.10+ com numpy e scipy (rode o preparar.py desta skill com --instalar).",
          file=sys.stderr)
    raise SystemExit(3)

def carregar(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255

def hsv(im):
    a = np.asarray(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).convert('HSV')).astype(np.float32) / 255
    return a[..., 0] * 360, a[..., 1], a[..., 2]

def de_hsv(h, s, v):
    a = np.stack([h / 360, s, v], -1)
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), 'HSV').convert('RGB')).astype(np.float32) / 255

def salvar_rgba(rgb, a, caminho):
    a = np.clip(a, 0, 1); rgb = np.clip(rgb, 0, 1) * (a > 0)[..., None]   # zera a cor onde é transparente: PNG bem menor
    arr = np.dstack([rgb, a])
    Image.fromarray((arr * 255).astype(np.uint8), 'RGBA').save(caminho, optimize=True)

def gradar(rgb, frio=.5, contraste=1.18, sat=1.05):
    """Gradação da referência: puxa para azul-lilás, esmaga pretos, contraste alto."""
    lum = rgb @ np.array([.299, .587, .114], np.float32)
    x = lum[..., None] + (rgb - lum[..., None]) * sat
    x = x * (1 - frio * .12) + frio * .12 * lum[..., None] * np.array([.86, .92, 1.18], np.float32)
    x = (x - .5) * contraste + .5 - .02
    return np.clip(x, 0, 1)

def no_quadro(arr, escala, x, y, W, H, modo=Image.LANCZOS):
    """Escala a imagem (H×W×C float) e cola num quadro W×H na posição (x, y)."""
    h, w = arr.shape[:2]; nw, nh = round(w * escala), round(h * escala)
    c = arr.shape[2]
    out = np.zeros((H, W, c), np.float32)
    canais = [np.asarray(Image.fromarray((np.clip(arr[..., i], 0, 1) * 65535).astype(np.uint16)).resize((nw, nh), modo)).astype(np.float32) / 65535 for i in range(c)]
    sc = np.stack(canais, -1)
    if escala > 1.15 and c >= 3:  # devolve nitidez à foto ampliada (só nas cores)
        rgb8 = Image.fromarray((np.clip(sc[..., :3], 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(2, 70, 2))
        sc = np.concatenate([np.asarray(rgb8).astype(np.float32) / 255, sc[..., 3:]], -1)
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + nw), min(H, y + nh)
    out[y0:y1, x0:x1] = sc[y0 - y:y1 - y, x0 - x:x1 - x]
    return out

def arvore(a):
    W, H = map(int, a.quadro.split('x'))
    im = carregar(a.foto); h, w = im.shape[:2]
    pil = Image.open(a.foto)   # PNG recortado (tools/recortar.py): o alfa vira o limite do objeto
    fora = (np.asarray(pil.getchannel('A')) < 128) if 'A' in pil.getbands() else np.zeros((h, w), bool)
    hue, s, v = hsv(im)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    lum = .3 * r + .59 * g + .11 * b
    h0, h1 = map(float, a.folha.split(','))
    ceu = ((b > r + .06) & (b >= g)) | ((lum > .62) & (s < .22)) | fora
    folha = (hue > h0) & (hue < h1) & (s > .35) & (v > .45) & ~ceu
    galho = ((lum < .42) | ((hue > 10) & (hue < 45) & (s > .18) & (lum < .55))) & ~ceu & ~folha
    if a.corte: folha[a.corte:] = False; galho[a.corte:] = False
    tudo = folha | galho
    # fica só com o maior pedaço conectado (a árvore principal; some arbustos e árvores do fundo)
    lab, n = nd.label(nd.binary_dilation(tudo, iterations=2))
    if n > 1:
        tam = nd.sum(np.ones_like(lab), lab, range(1, n + 1)); k = 1 + int(np.argmax(tam))
        dentro = lab == k; folha &= dentro; galho &= dentro; tudo = folha | galho
    # alfa macio: borda de 1 px suavizada (sem halo de céu)
    def macio(m): return np.clip(nd.gaussian_filter(m.astype(np.float32), .7) * 1.6, 0, 1)
    a_tudo, a_galho, a_folha = macio(tudo), macio(galho), macio(folha)
    base = gradar(im)
    # recolor: folhas/flores para outro matiz (variação por ruído para parecer folhagem)
    rng = np.random.default_rng(7)
    ruido = nd.gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), 3); ruido /= ruido.std() + 1e-6
    hh = (a.recolor + ruido * 12) % 360
    ss = np.clip(s * .7 + .06, 0, 1); vv = np.clip(.22 + (v - .5) * .65 + ruido * .045, 0, 1)
    rec = gradar(de_hsv(hh, ss, vv))
    # copa um pouco mais cheia: as manchas de folha crescem 1–2 px (máximo local das cores recoloridas)
    folha_d = nd.binary_dilation(folha, iterations=2) & ~galho
    rec_cheio = np.stack([nd.maximum_filter(np.where(folha, rec[..., k], 0), size=5) for k in range(3)], -1)
    rec = np.where(folha[..., None], rec, np.where(folha_d[..., None], rec_cheio * .85, base))
    a_rec = macio(tudo | folha_d)
    os.makedirs(a.saida, exist_ok=True)
    put = lambda arr: no_quadro(arr, a.escala, a.x, a.y, W, H)
    O = lambda nome: os.path.join(a.saida, nome)
    q_base, q_tudo = put(base), put(a_tudo[..., None])[..., 0]
    salvar_rgba(q_base, q_tudo, O('original.png'))
    salvar_rgba(q_base, put(a_galho[..., None])[..., 0], O('galhos.png'))
    salvar_rgba(put(rec), put(a_rec[..., None])[..., 0], O('recolor.png'))
    # silhueta da copa: fecha os buracos, dilata e arredonda (contorno ondulado do negativo)
    esc = a.escala
    sil = nd.binary_closing(tudo, iterations=int(6 / esc) + 2)
    sil = nd.binary_fill_holes(sil)
    q_sil = put(sil.astype(np.float32)[..., None])[..., 0] > .5
    q_sil = nd.binary_dilation(q_sil, iterations=16)
    q_sil = nd.gaussian_filter(q_sil.astype(np.float32), 9) > .45
    salvar_rgba(np.ones((H, W, 3), np.float32), q_sil.astype(np.float32), O('silhueta.png'))
    # negativo de tinta: preto + galhos brancos + bordas finas (Sobel) + pontos de cor onde há folha/flor
    q_g = put(galho.astype(np.float32)[..., None])[..., 0]
    q_lum = put(lum[..., None])[..., 0]
    gx, gy = nd.sobel(q_lum, 1), nd.sobel(q_lum, 0); borda = np.hypot(gx, gy)
    gm = q_g > .35
    contorno = gm & ~nd.binary_erosion(gm, iterations=2)          # galho vira contorno fino (tronco = 2 linhas)
    linhas = np.clip(contorno * 1.0 + ((borda > .7) & (q_tudo > .5)) * .85, 0, 1)
    q_f = put(folha.astype(np.float32)[..., None])[..., 0]
    rng = np.random.default_rng(3)
    pontos = (q_f > .5) & (rng.random((H, W)) < .018)
    cores = np.array([[1, .86, .1], [1, .72, .05], [.2, .85, .8], [.95, .3, .6], [.55, .9, .3]], np.float32)
    idx = rng.integers(0, len(cores), (H, W)); idx[rng.random((H, W)) < .4] = 0
    tinta = np.zeros((H, W, 3), np.float32)
    tinta += linhas[..., None] * np.array([.96, .96, .94], np.float32)
    pt = nd.grey_dilation(pontos.astype(np.float32), size=(3, 3))
    tinta = np.where(pt[..., None] > 0, cores[idx], tinta)
    salvar_rgba(tinta, q_sil.astype(np.float32), O('tinta.png'))
    # smear: cada faixa horizontal da tinta esticada a partir de uma coluna (datamosh)
    sm = tinta.copy(); sa = q_sil.astype(np.float32).copy()
    y = 0
    while y < H:
        bh = int(rng.integers(3, 18))
        if rng.random() < .55:
            x0 = int(rng.integers(0, W)); comp = int(rng.integers(40, 260)); dirx = 1 if rng.random() < .5 else -1
            xs = np.arange(W)
            fora = ((xs - x0) * dirx > 0) & (np.abs(xs - x0) < comp)
            src = np.where(fora, x0, xs)
            sm[y:y + bh] = tinta[y:y + bh][:, src]; sa[y:y + bh] = np.maximum(sa[y:y + bh], q_sil[y:y + bh][:, src] * fora[None])
        y += bh
    salvar_rgba(sm, sa, O('smear.png'))
    # barras: silhueta pixelada (degraus de 14 px) + colunas de pontos brancos
    cel = 14
    pix = q_sil[::cel, ::cel].repeat(cel, 0).repeat(cel, 1)[:H, :W]
    yy, xx = np.mgrid[0:H, 0:W]
    col = (xx % 9 < 2) & (yy % 7 < 4)
    falha = np.random.default_rng(5).random(W // 9 + 2)[xx // 9] < .25
    branco = col & ~falha
    rgb = np.where(branco[..., None], np.array([.92, .93, .95], np.float32), np.array([.02, .02, .03], np.float32))
    salvar_rgba(rgb, pix.astype(np.float32) * .96, O('barras.png'))
    ys, xs = np.nonzero(q_sil)
    meta = {'quadro': [W, H], 'caixa_copa': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
            'escala': a.escala, 'x': a.x, 'y': a.y, 'pe_do_tronco_y': int(a.y + (a.corte or h) * a.escala)}
    json.dump(meta, open(O('meta.json'), 'w', encoding="utf-8", newline="\n"), indent=1)
    print('versões em', a.saida, meta)
    if a.prova:
        tiles = []
        for n in ['original', 'galhos', 'recolor', 'tinta', 'smear', 'barras']:
            t = Image.open(O(n + '.png')); bg = Image.new('RGBA', t.size, (120, 146, 190, 255)); bg.alpha_composite(t)
            tiles.append(bg.convert('RGB').resize((W // 4, H // 4)))
        sheet = Image.new('RGB', (W // 4 * len(tiles), H // 4))
        for i, t in enumerate(tiles): sheet.paste(t, (i * W // 4, 0))
        os.makedirs('previews', exist_ok=True); sheet.save('previews/versoes.jpg', quality=85); print('prova: previews/versoes.jpg')

def fbm(h, w, rng, oitavas=5, base=3):
    out = np.zeros((h, w), np.float32); amp = 1
    for o in range(oitavas):
        f = base * 2 ** o
        g = rng.standard_normal((f + 3, int(f * w / h) + 3)).astype(np.float32)
        up = np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC))
        out += up * amp; amp *= .5
    return out

def iridescente(a):
    """Filme holográfico: ruído com dobra de domínio (2 níveis) → rampa de cores de filme fino + cristas brilhantes."""
    W, H = a.w, a.h; w, h = W * 2 // 3, H * 2 // 3
    rng = np.random.default_rng(a.seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    q1, q2 = fbm(h, w, rng, 5, 2), fbm(h, w, rng, 5, 2)
    r1, r2 = fbm(h, w, rng, 4, 4), fbm(h, w, rng, 4, 4)
    xw, yw = xx + q1 * 80 + r1 * 18, yy + q2 * 80 + r2 * 18
    v = fbm(h, w, rng, 6, 2)
    v = nd.map_coordinates(v, [np.clip(yw, 0, h - 1), np.clip(xw, 0, w - 1)], order=1)
    v = (v - v.min()) / (v.max() - v.min() + 1e-6)
    paradas = np.array([[.97, .9, .84], [.98, .8, .82], [.93, .35, .7], [.3, .16, .5], [.15, .75, .82],
                        [.6, .95, .85], [.98, .92, .45], [.97, .9, .84]], np.float32)
    t = (v * 3.4) % 1 * (len(paradas) - 1)
    i0 = np.floor(t).astype(int); fr = (t - i0)[..., None]
    rgb = paradas[i0] * (1 - fr) + paradas[np.minimum(i0 + 1, len(paradas) - 1)] * fr
    gx, gy = np.gradient(v); g = np.hypot(gx, gy)
    crista = np.clip(g * 260 - .5, 0, 1) ** 1.5                     # brilho branco nas dobras
    sombra = np.clip(1 - np.abs(((v * 3.4) % 1) - .5) * 14, 0, 1)   # fio escuro onde a cor "vira"
    rgb = np.clip(rgb + crista[..., None] * .45 - sombra[..., None] * .35 * np.array([.6, .8, .5], np.float32), 0, 1)
    img = Image.fromarray((rgb * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.UnsharpMask(3, 120, 2))
    arr = np.asarray(img).astype(np.float32) / 255
    # riscos verticais finos (glitch) em algumas colunas
    cols = rng.random(W) < .012
    arr[:, cols] = arr[:, cols] * .55
    Image.fromarray((arr * 255).astype(np.uint8)).save(a.saida, quality=90)
    print('iridescente:', a.saida)

def recorte(im, caixa):
    if not caixa: return im
    h, w = im.shape[:2]; x0, y0, x1, y1 = map(float, caixa.split(','))
    return im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]

def cobrir(im, W, H):
    h, w = im.shape[:2]; k = max(W / w, H / h)
    pil = Image.fromarray((im * 255).astype(np.uint8)).resize((round(w * k), round(h * k)), Image.LANCZOS)
    x0, y0 = (pil.width - W) // 2, (pil.height - H) // 2
    return np.asarray(pil.crop((x0, y0, x0 + W, y0 + H))).astype(np.float32) / 255

def rampa(lum, paradas):
    """Mapeia a luminância numa rampa de cores (escuro → claro): dá o céu lilás-azulado da referência."""
    p = np.array(paradas, np.float32) / 255; n = len(p) - 1
    t = np.clip(lum, 0, 1) * n; i0 = np.minimum(np.floor(t).astype(int), n - 1); f = (t - i0)[..., None]
    return p[i0] * (1 - f) + p[i0 + 1] * f

CEUS = {  # escuro → médio → claro (hex da referência: #7692bb #96a4c6 #c9c9d0 #425b91 #2a4990)
    'azul':   [(40, 52, 98), (66, 91, 145), (118, 146, 187), (166, 176, 206), (226, 226, 234)],
    'claro':  [(120, 132, 170), (160, 170, 204), (200, 204, 224), (228, 228, 238), (246, 246, 250)],
    'escuro': [(8, 14, 40), (22, 38, 92), (42, 73, 144), (96, 118, 180), (170, 182, 214)],
}

def ceu(a):
    im = cobrir(recorte(carregar(a.foto), a.caixa), a.w, a.h)
    lum = im @ np.array([.299, .587, .114], np.float32)
    lum = (lum - np.percentile(lum, 1)) / (np.percentile(lum, 99.5) - np.percentile(lum, 1) + 1e-6)
    for nome, par in CEUS.items():
        arr = rampa(lum, par) * .88 + im * .12
        Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(f'{a.saida}_{nome}.jpg', quality=90)
    print('céus:', a.saida + '_{' + ','.join(CEUS) + '}.jpg')

def chao(a):
    im = recorte(carregar(a.foto), a.caixa)
    if a.achatar != 1:
        h, w = im.shape[:2]; im = np.asarray(Image.fromarray((im * 255).astype(np.uint8)).resize((w, round(h * a.achatar)), Image.LANCZOS)).astype(np.float32) / 255
    im = cobrir(im, a.w, a.h)
    pil = Image.fromarray((im * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(a.desfoque))
    im = np.asarray(pil).astype(np.float32) / 255
    im = gradar(im, frio=.9 if a.tom == 'frio' else .4, contraste=1.15, sat=1.0)
    y = np.arange(a.h, dtype=np.float32)[:, None] / a.h
    rng = np.random.default_rng(1)
    borda = .16 + nd.gaussian_filter1d(rng.standard_normal(a.w).astype(np.float32), 18)[None, :] * .25
    alfa = np.clip((y - borda + .1) / .12, 0, 1)
    alfa = np.broadcast_to(alfa, (a.h, a.w))
    salvar_rgba(im, alfa, a.saida)
    print('chão:', a.saida)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('arvore'); p.add_argument('foto'); p.add_argument('saida')
    p.add_argument('--quadro', default='1080x1920'); p.add_argument('--escala', type=float, default=1.0)
    p.add_argument('--x', type=int, default=0); p.add_argument('--y', type=int, default=0)
    p.add_argument('--folha', default='28,70'); p.add_argument('--recolor', type=float, default=100)
    p.add_argument('--corte', type=int, default=0); p.add_argument('--prova', action='store_true')
    p = sp.add_parser('iridescente'); p.add_argument('saida'); p.add_argument('--w', type=int, default=1080)
    p.add_argument('--h', type=int, default=1920); p.add_argument('--seed', type=int, default=3)
    p = sp.add_parser('ceu'); p.add_argument('foto'); p.add_argument('saida'); p.add_argument('--w', type=int, default=1200)
    p.add_argument('--h', type=int, default=1560); p.add_argument('--caixa')
    p = sp.add_parser('chao'); p.add_argument('foto'); p.add_argument('saida'); p.add_argument('--w', type=int, default=1080)
    p.add_argument('--h', type=int, default=460); p.add_argument('--caixa'); p.add_argument('--desfoque', type=float, default=5)
    p.add_argument('--achatar', type=float, default=1); p.add_argument('--tom', default='frio')
    a = ap.parse_args(); {'arvore': arvore, 'iridescente': iridescente, 'ceu': ceu, 'chao': chao}[a.cmd](a)
