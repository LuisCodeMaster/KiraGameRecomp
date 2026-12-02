"""Prepara a recompilação a partir da SUA ROM de Death Note: Kira Game.

Uso:
    python scripts/preparar.py caminho/da/rom.nds [--checar]
    python scripts/preparar.py rom_traduzida.nds --original rom_japonesa.nds [--checar]

Com --original, a ROM traduzida (patch em inglês da AGT Team, a sua em PT-BR...) é a que roda, mas
onde começa e termina cada função vem da ROM japonesa original. O patch de tradução muda um pouco o
código (fonte de largura variável) e isso confunde a análise do dsd; o código novo que o patch põe
é achado comparando as duas ROMs e vira função também (veja patch_codigo.py).

Passos:
    1. dsd rom extract  -> extract/   (código e arquivos do jogo, separados)
    2. dsd init         -> config/    (onde começa e termina cada função, ARM ou Thumb, referências)
    3. tools/recomp     -> gen/       (uma função C pra cada função do jogo)
    4. --checar: compila o gen/ com o clang, pra conferir que o C gerado está correto.

Tudo isso fica só no seu PC: extract/, config/ e gen/ vêm da ROM e estão no .gitignore.

O dsd (ds-decomp) é procurado, nesta ordem, na variável DSD, em tools/dsd/ e no PATH.
Testado com o ds-decomp-cli 0.12.1.
"""

import glob
import os
import shutil
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = ".exe" if os.name == "nt" else ""


def achar_dsd():
    candidatos = [os.environ.get("DSD", ""), os.path.join(RAIZ, "tools", "dsd", "dsd" + EXE), shutil.which("dsd")]
    for c in candidatos:
        if c and os.path.isfile(c):
            return c
    sys.exit("Não achei o dsd (ds-decomp).\n"
             "Baixe em https://github.com/AetiasHax/ds-decomp/releases e coloque o dsd" + EXE +
             " em tools/dsd/,\nou compile com: cargo install --git https://github.com/AetiasHax/ds-decomp dsd")


def rodar(cmd, **kw):
    print("> " + " ".join(cmd), flush=True)
    r = subprocess.run(cmd, **kw)
    if r.returncode != 0:
        sys.exit("Falhou: " + cmd[0])


def checar(gen):
    cc = shutil.which("clang") or shutil.which("gcc")
    if not cc:
        sys.exit("Pra --checar é preciso o clang ou o gcc no PATH.")
    arquivos = sorted(glob.glob(os.path.join(gen, "*.c")))
    falhas = 0
    for i, f in enumerate(arquivos, 1):
        print(f"[{i}/{len(arquivos)}] {os.path.basename(f)}", flush=True)
        r = subprocess.run([cc, "-std=c11", "-fsyntax-only", "-w", "-I", os.path.join(RAIZ, "runtime"), "-I", gen, f])
        falhas += r.returncode != 0
    if falhas:
        sys.exit(f"{falhas} arquivo(s) com erro de compilação.")
    print(f"Os {len(arquivos)} arquivos gerados compilam sem erro.")


def main():
    argv = sys.argv[1:]
    original = None
    if "--original" in argv:
        i = argv.index("--original")
        if i + 1 >= len(argv):
            sys.exit(__doc__)
        original = os.path.abspath(argv[i + 1])
        del argv[i:i + 2]
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1 or not os.path.isfile(args[0]) or (original and not os.path.isfile(original)):
        sys.exit(__doc__)
    rom = os.path.abspath(args[0])
    dsd = achar_dsd()
    extract = os.path.join(RAIZ, "extract")
    config = os.path.join(RAIZ, "config")
    gen = os.path.join(RAIZ, "gen")
    for pasta in (extract, config, gen):
        shutil.rmtree(pasta, ignore_errors=True)
    base = os.path.join(RAIZ, "extract_original") if original else extract
    shutil.rmtree(base, ignore_errors=True)
    rodar([dsd, "rom", "extract", "--rom", original or rom, "--output-path", base])
    rodar([dsd, "init", "--rom-config", os.path.join(base, "config.yaml"), "--output-path", config,
           "--build-path", os.path.join(RAIZ, "build")])
    if original:
        rodar([dsd, "rom", "extract", "--rom", rom, "--output-path", extract])
    # A assinatura do ARM9 da ROM que vai rodar: o código gerado guarda os endereços dos textos e dados do ARM9,
    # então o runtime recusa uma ROM com outro ARM9 (texto do bin.txt mudado e ROM gerada de novo).
    import struct, zlib
    with open(rom, "rb") as f:
        dados = f.read()
    off, _, _, tam = struct.unpack_from("<IIII", dados, 0x20)
    with open(os.path.join(extract, "arm9_rom.crc32"), "w") as f:
        f.write("%08x\n" % zlib.crc32(dados[off:off + tam]))
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import patch_codigo
        patch_codigo.ajustar(base, extract, config)
    recomp = [sys.executable, "-I", os.path.join(RAIZ, "tools", "recomp", "recomp.py"), RAIZ, gen,
              "--extract", extract]
    try:
        import capstone  # noqa: F401  (só pros comentários de disassembly no C gerado)
    except ImportError:
        recomp.append("--no-comments")
    rodar(recomp)
    if "--checar" in sys.argv:
        checar(gen)
    print("\nPronto. O C gerado está em gen/.")


if __name__ == "__main__":
    main()
