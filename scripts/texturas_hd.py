"""Faz o pacote de texturas HD a partir das texturas exportadas pelo jogo.

Como usar:
  1. Crie a pasta mods/textures/dump (ao lado do KiraGameRecomp) e jogue: cada textura 3D nova que aparecer
     (retratos, fundos) é salva lá como <código>.png.
  2. Rode:  python scripts/texturas_hd.py caminho/mods/textures
     Cada PNG de dump/ ganha uma versão 4x maior em mods/textures/ (a pasta que o jogo lê).
  3. Abra o jogo de novo: o log mostra "gx: texture ... replaced (4x)" para cada uma.

Métodos (--metodo):
  lanczos     (padrão) só precisa do Pillow: pip install pillow
  realesrgan  usa o realesrgan-ncnn-vulkan (IA, bem melhor para desenho/anime). Baixe em
              https://github.com/xinntao/Real-ESRGAN/releases e passe o executável com --exe.
              O modelo padrão é o realesrgan-x4plus-anime (--modelo para trocar).

Texturas que você já editou à mão em mods/textures/ não são sobrescritas (use --refazer para refazer todas).
Você pode editar qualquer PNG gerado no GIMP: o tamanho tem que ser 1 a 8 vezes o original (mesma proporção).
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile

try:
    from PIL import Image
except ImportError:
    sys.exit("Precisa do Pillow: pip install pillow")


def lanczos(src, dst, escala):
    im = Image.open(src).convert("RGBA")
    w, h = im.size
    # Pré-multiplica pelo alfa para não criar bordas escuras em volta das partes transparentes.
    r, g, b, a = im.split()
    pre = Image.merge("RGB", [Image.composite(c, Image.new("L", im.size, 0), a) for c in (r, g, b)])
    pre = pre.resize((w * escala, h * escala), Image.LANCZOS)
    a2 = a.resize((w * escala, h * escala), Image.LANCZOS)
    out = Image.new("RGBA", pre.size)
    px_pre, px_a, px_out = pre.load(), a2.load(), out.load()
    for y in range(pre.size[1]):
        for x in range(pre.size[0]):
            al = px_a[x, y]
            if al == 0:
                px_out[x, y] = (0, 0, 0, 0)
                continue
            cr, cg, cb = px_pre[x, y]
            px_out[x, y] = (min(255, cr * 255 // al), min(255, cg * 255 // al), min(255, cb * 255 // al), al)
    out.save(dst)


def realesrgan(src, dst, escala, exe, modelo):
    im = Image.open(src).convert("RGBA")
    w, h = im.size
    with tempfile.TemporaryDirectory() as tmp:
        rgb_in, rgb_out = os.path.join(tmp, "in.png"), os.path.join(tmp, "out.png")
        # A IA trabalha a cor; o alfa (recorte do retrato) é ampliado à parte, com Lanczos.
        fundo = Image.new("RGB", im.size, (0, 0, 0))
        fundo.paste(im.convert("RGB"), mask=im.split()[3])
        fundo.save(rgb_in)
        r = subprocess.run([exe, "-i", rgb_in, "-o", rgb_out, "-n", modelo, "-s", "4"], capture_output=True, text=True)
        if r.returncode != 0 or not os.path.isfile(rgb_out):
            raise RuntimeError(r.stderr.strip() or "o realesrgan falhou")
        cor = Image.open(rgb_out).convert("RGB")
        if escala != 4:
            cor = cor.resize((w * escala, h * escala), Image.LANCZOS)
        alfa = im.split()[3].resize(cor.size, Image.LANCZOS)
        cor.putalpha(alfa)
        cor.save(dst)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta", help="a pasta mods/textures (com dump/ dentro)")
    ap.add_argument("--metodo", choices=("lanczos", "realesrgan"), default="lanczos")
    ap.add_argument("--escala", type=int, default=4, choices=range(2, 9), metavar="2-8")
    ap.add_argument("--exe", help="o realesrgan-ncnn-vulkan(.exe)")
    ap.add_argument("--modelo", default="realesrgan-x4plus-anime")
    ap.add_argument("--refazer", action="store_true", help="refaz também as que já existem")
    a = ap.parse_args()
    dump = os.path.join(a.pasta, "dump")
    if not os.path.isdir(dump):
        sys.exit("Não achei %s. Crie essa pasta, jogue um pouco e rode de novo." % dump)
    if a.metodo == "realesrgan":
        a.exe = a.exe or shutil.which("realesrgan-ncnn-vulkan")
        if not a.exe or not os.path.isfile(a.exe):
            sys.exit("Passe o executável do Real-ESRGAN com --exe")
    nomes = sorted(n for n in os.listdir(dump) if n.lower().endswith(".png"))
    feitas = puladas = 0
    for i, n in enumerate(nomes, 1):
        dst = os.path.join(a.pasta, n)
        if os.path.exists(dst) and not a.refazer:
            puladas += 1
            continue
        print("[%d/%d] %s" % (i, len(nomes), n), flush=True)
        try:
            if a.metodo == "lanczos":
                lanczos(os.path.join(dump, n), dst, a.escala)
            else:
                realesrgan(os.path.join(dump, n), dst, a.escala, a.exe, a.modelo)
            feitas += 1
        except Exception as e:  # uma textura com problema não para as outras
            print("  erro:", e)
    print("Pronto: %d texturas HD feitas, %d já existiam." % (feitas, puladas))


if __name__ == "__main__":
    main()
