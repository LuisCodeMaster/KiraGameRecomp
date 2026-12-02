"""Gera o código do jogo para o Android (libeggoftime_game.so, ARM64) a partir do gen/ do preparar.py.

O APK público (página de Releases, versão "android") só tem o runtime: na primeira abertura ele pede a ROM e este
arquivo. Gere de novo sempre que rodar o preparar.py (ROM nova, bin.txt mudado). O arquivo vem da sua ROM: é só
seu, não publique.

Uso:
    python scripts/jogo_android.py [--ndk CAMINHO_DO_NDK] [--saida libeggoftime_game.so]

Precisa do NDK do Android (Android Studio > SDK Manager > SDK Tools > NDK). Sem --ndk, procura em
ANDROID_NDK_HOME, ANDROID_NDK_ROOT e na pasta de SDK padrão do Android Studio.
"""
import concurrent.futures
import glob
import os
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALVO = "aarch64-linux-android24"


def achar_ndk():
    if "--ndk" in sys.argv:
        return sys.argv[sys.argv.index("--ndk") + 1]
    for var in ("ANDROID_NDK_HOME", "ANDROID_NDK_ROOT"):
        if os.environ.get(var):
            return os.environ[var]
    sdks = [os.environ.get("ANDROID_HOME", ""), os.environ.get("ANDROID_SDK_ROOT", ""),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Android", "Sdk"),
            os.path.expanduser("~/Android/Sdk"), os.path.expanduser("~/Library/Android/sdk")]
    for sdk in sdks:
        ndks = sorted(glob.glob(os.path.join(sdk, "ndk", "*"))) if sdk else []
        if ndks:
            return ndks[-1]
    sys.exit("NDK não encontrado: instale pelo SDK Manager do Android Studio ou passe --ndk <pasta>.")


def main():
    gen = os.path.join(RAIZ, "gen")
    fontes = sorted(glob.glob(os.path.join(gen, "*.c")))
    if not fontes:
        sys.exit("gen/ está vazio: rode antes python scripts/preparar.py <ROM> --original <ROM japonesa>.")
    saida = sys.argv[sys.argv.index("--saida") + 1] if "--saida" in sys.argv else os.path.join(RAIZ, "libeggoftime_game.so")
    ndk = achar_ndk()
    bins = glob.glob(os.path.join(ndk, "toolchains", "llvm", "prebuilt", "*", "bin"))
    if not bins:
        sys.exit("Pasta do NDK sem toolchains/llvm/prebuilt: %s" % ndk)
    clang = os.path.join(bins[0], "clang.exe" if os.name == "nt" else "clang")
    base = [clang, "--target=" + ALVO, "-fPIC"]
    flags = base + ["-O1", "-w", "-fwrapv", "-std=c11", "-DNDEBUG", "-DEGG_SINGLE_SCREEN=0", "-mno-outline-atomics",
                    "-I" + os.path.join(RAIZ, "runtime"), "-I" + gen]
    with tempfile.TemporaryDirectory() as tmp:
        def compilar(c):
            o = os.path.join(tmp, os.path.basename(c)[:-2] + ".o")
            subprocess.run(flags + ["-c", c, "-o", o], check=True)
            return o
        print("Compilando %d arquivos de gen/ para ARM64 (Android)..." % len(fontes))
        with concurrent.futures.ThreadPoolExecutor(os.cpu_count() or 4) as ex:
            objs = list(ex.map(compilar, fontes))
        # O código do jogo usa as funções do runtime (libmain.so, dentro do APK): um libmain.so vazio só para o
        # ligador anotar a dependência; os símbolos são resolvidos no aparelho.
        vazio = os.path.join(tmp, "vazio.c")
        open(vazio, "w").close()
        stub = os.path.join(tmp, "libmain.so")
        subprocess.run(base + ["-shared", "-nostdlib", "-Wl,-soname,libmain.so", vazio, "-o", stub], check=True)
        subprocess.run(base + ["-shared", "-nostdlib", "-Wl,-soname,libeggoftime_game.so", "-Wl,-z,max-page-size=16384",
                               "-Wl,-z,noexecstack", "-Wl,-z,now", "-Wl,--build-id=sha1", "-s", "-o", saida]
                       + objs + [stub], check=True)
    print("Pronto: %s\nCopie para o celular e escolha esse arquivo quando o app pedir." % saida)


if __name__ == "__main__":
    main()
