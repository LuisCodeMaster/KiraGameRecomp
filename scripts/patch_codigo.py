"""Ajusta o config/ do dsd (feito da ROM japonesa original) para uma ROM com patch de tradução.

O patch da AGT Team (e a tradução PT-BR feita com a mesma ferramenta) troca algumas instruções do
ARM9 por desvios (b/bl) para código novo, escrito numa área que no jogo original era dado. Aqui:
  1. comparamos o arm9.bin original com o do patch, palavra por palavra;
  2. todo desvio que mudou e vai para um endereço que não é começo de função vira uma função nova
     (e seguimos os desvios dela, para achar o resto do código novo);
  3. tiramos os símbolos de dado e as relocações que caem em cima do código novo ou de palavras
     que o patch mudou (elas descreviam o conteúdo antigo).
Funções originais continuam com o mesmo tamanho; um desvio do código novo de volta para o meio de
uma função vira uma "entrada" no recompilador, como qualquer outro.
"""

import os
import re
import struct

SYM = re.compile(r"^(\S+) kind:(\w+)(?:\(([^)]*)\))? addr:0x([0-9a-fA-F]+)")


def _sext(v, bits):
    m = 1 << (bits - 1)
    return (v & (m - 1)) - (v & m)


def _ler_yaml(caminho):
    out = {}
    with open(caminho) as f:
        for linha in f:
            if ":" in linha and not linha.startswith(" "):
                k, v = linha.split(":", 1)
                out[k.strip()] = v.strip().strip("'\"")
    return out


def _desvio(w, a):
    """Destino de um B/BL ARM em a, ou None."""
    if (w >> 25) & 7 != 5 or (w >> 28) == 0xF:
        return None
    return a + 8 + (_sext(w & 0xFFFFFF, 24) << 2)


def _fim(dados, base, inicio, limite):
    """Primeiro endereço depois do código que começa em inicio (para no desvio ou retorno incondicional)."""
    a = inicio
    while a < limite and a - base + 4 <= len(dados):
        w = struct.unpack_from("<I", dados, a - base)[0]
        cond = w >> 28
        a += 4
        if cond != 0xE:
            continue
        if (w >> 25) & 7 == 5 and not (w >> 24) & 1:  # b incondicional
            return a
        if (w & 0x0FFFFFFF) == 0x012FFF1E or (w & 0x0E108000) == 0x08108000 or (w & 0x0FFFFFFF) == 0x01A0F00E:
            return a
        if (w & 0x0FFFF000) == 0x01A0F000:  # mov pc, rX
            return a
    return a


def ajustar(extract_original, extract_patch, config):
    y = _ler_yaml(os.path.join(extract_original, "arm9", "arm9.yaml"))
    base = int(y["base_address"])
    orig = open(os.path.join(extract_original, "arm9", "arm9.bin"), "rb").read()
    novo = open(os.path.join(extract_patch, "arm9", "arm9.bin"), "rb").read()
    sym_path = os.path.join(config, "arm9", "symbols.txt")
    rel_path = os.path.join(config, "arm9", "relocs.txt")
    linhas = open(sym_path).read().splitlines()

    funcoes = {}
    for l in linhas:
        m = SYM.match(l)
        if m and m.group(2) == "function":
            funcoes[int(m.group(4), 16)] = l
    fim_modulo = base + len(novo)

    mudadas = [base + i for i in range(0, min(len(orig), len(novo)) - 3, 4)
               if orig[i:i + 4] != novo[i:i + 4]]
    if len(novo) > len(orig):
        mudadas += [base + i for i in range(len(orig) - len(orig) % 4, len(novo) - 3, 4)]

    def dentro_de_funcao_original(a):
        # a é código de uma função original se cai no tamanho declarado dela
        for f, l in funcoes.items():
            if f <= a:
                tam = int(re.search(r"size=0x([0-9a-f]+)", l).group(1), 16)
                if a < f + tam:
                    return True
        return False

    novas = {}  # início -> fim
    fila = []
    for a in mudadas:
        w = struct.unpack_from("<I", novo, a - base)[0]
        t = _desvio(w, a)
        if t is None or not (base <= t < fim_modulo) or t in funcoes:
            continue
        # só código vindo de uma função original ou de código novo
        if dentro_de_funcao_original(a) and not dentro_de_funcao_original(t):
            fila.append(t)
    while fila:
        t = fila.pop()
        if t in novas or t in funcoes:
            continue
        fim = _fim(novo, base, t, fim_modulo)
        novas[t] = fim
        for a in range(t, fim, 4):
            w = struct.unpack_from("<I", novo, a - base)[0]
            d = _desvio(w, a)
            if d is not None and base <= d < fim_modulo and d not in funcoes and not dentro_de_funcao_original(d):
                fila.append(d)

    # Funções novas encostadas: cada uma vai até o começo da próxima, se for antes do fim achado.
    inicios = sorted(novas)
    for i, t in enumerate(inicios):
        if i + 1 < len(inicios) and inicios[i + 1] < novas[t]:
            novas[t] = inicios[i + 1]

    def em_codigo_novo(a):
        return any(t <= a < f for t, f in novas.items())

    trocadas = set(mudadas)
    saida = []
    for l in linhas:
        m = SYM.match(l)
        if m and m.group(2) != "function" and em_codigo_novo(int(m.group(4), 16)):
            continue
        saida.append(l)
    for t in inicios:
        saida.append("func_%08x kind:function(arm,size=0x%x) addr:0x%08x" % (t, novas[t] - t, t))
    with open(sym_path, "w") as f:
        f.write("\n".join(saida) + "\n")

    rels = open(rel_path).read().splitlines()
    fica = []
    tiradas = 0
    for l in rels:
        m = re.match(r"from:0x([0-9a-fA-F]+)", l.strip())
        if m:
            a = int(m.group(1), 16)
            if a in trocadas or em_codigo_novo(a):
                tiradas += 1
                continue
        fica.append(l)
    with open(rel_path, "w") as f:
        f.write("\n".join(fica) + "\n")

    print("patch: %d palavras mudadas no ARM9, %d funções novas (%s), %d relocações antigas tiradas"
          % (len(mudadas), len(novas), ", ".join("0x%08x" % t for t in inicios), tiradas))
