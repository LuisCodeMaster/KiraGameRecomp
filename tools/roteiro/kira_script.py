"""Roteiros do Death Note: Kira Game (data/script/story*.bin): desmonta para texto e monta de volta.

Uso:
    python kira_script.py dis story01.bin story01.txt
    python kira_script.py asm story01.txt story01.bin

Formato do .bin (descoberto pelo KiraGameRecomp):
    cabeçalho: u32 0x10, u32 número de funções, u32 número de instruções, u32 0
    funções: 0x90 bytes cada: nome[32], u32 início (índice da instrução; nas nativas, o número da nativa),
             u32 tamanho (0 nas nativas), u32 nº de parâmetros, e 25 u32 (tipos dos parâmetros, 1 = inteiro)
    instruções: 16 bytes cada: u32 op, u32 t, u32 v, u32 aux
    strings: no fim, terminadas em 0 (load_scenario "deathnote01_05.bin")

Máquina de pilha. Instruções conhecidas:
    push N        02 t=1 v=N       empilha um inteiro
    pushs "txt"   02 t=3 v=offset  empilha uma string (offset na tabela de strings)
    line N        02 t=2 v=N       marcador (número de linha do código-fonte original), seguido de "end"
    arg K         00 t=K v=1       empilha o parâmetro K da função
    ref K         01 t=K v=1       endereço do parâmetro/variável K (para atribuição)
    call NOME     10 aux=função    chama (argumentos já empilhados; empilha o retorno)
    drop          03               descarta o topo
    end           13               fim de comando (descarta o marcador de linha)
    jz N @Lx      0e t=N aux=alvo  se o topo for 0, pula para o rótulo Lx ("label Lx") da função
    jmp N @Lx     0d t=N aux=alvo  pula sempre (N: número do rótulo no compilador original, tanto faz)
    ret           0c               retorna (valor no topo)
    add 05, mul 07, sub? 04 (com ref: x -= y), neg 0a, eq 0b t=0x22
Instruções desconhecidas saem como "op XX t v".
Os textos são números: parte * 1000 + linha do arquivo de cenário (8301057 = parte 8301, linha 57).
No .txt, aux só aparece quando não é o "herdado" da instrução anterior (como o compilador original fazia).
"""

import re
import struct
import sys

NAMES = {0x05: "add", 0x07: "mul", 0x04: "sub", 0x0a: "neg", 0x0c: "ret", 0x03: "drop", 0x13: "end"}
BY_NAME = {v: k for k, v in NAMES.items()}


def load(path):
    d = open(path, "rb").read()
    hs, nf, ni, z = struct.unpack_from("<4I", d, 0)
    funcs = []
    for i in range(nf):
        o = hs + i * 0x90
        name = d[o:o + 32].split(b"\0")[0].decode()
        w = list(struct.unpack_from("<28I", d, o + 32))
        funcs.append({"name": name, "start": w[0], "len": w[1], "rest": w[2:]})
    cb = hs + nf * 0x90
    ins = [list(struct.unpack_from("<4I", d, cb + i * 16)) for i in range(ni)]
    return funcs, ins, d[cb + ni * 16:]


def string_at(strs, o):
    return strs[o:].split(b"\0")[0].decode("cp932")


def dis(src, dst):
    funcs, ins, strs = load(src)
    out = ["# " + src + " desmontado por kira_script.py", ""]
    offs = {}
    o = 0
    for s in strs.split(b"\0")[:-1]:
        offs[o] = s
        out.append('string "%s"' % s.decode("cp932"))
        o += len(s) + 1
    out.append("")
    carry = 0
    order = sorted(range(len(funcs)), key=lambda i: (funcs[i]["len"] == 0, funcs[i]["start"] if funcs[i]["len"] else 0))
    for i, f in enumerate(funcs):
        rest = ",".join(str(x) for x in f["rest"])
        if f["len"] == 0:
            out.append("native %s %d %s" % (f["name"], f["start"], rest))
    out.append("")
    for fi in sorted((i for i, f in enumerate(funcs) if f["len"]), key=lambda i: funcs[i]["start"]):
        f = funcs[fi]
        out.append("func %s %s" % (f["name"], ",".join(str(x) for x in f["rest"])))
        targets = {ins[k][3] for k in range(f["start"], f["start"] + f["len"]) if ins[k][0] in (0x0d, 0x0e) and ins[k][2] == 0}
        for k in range(f["start"], f["start"] + f["len"]):
            op, t, v, aux = ins[k]
            rel = k - f["start"]
            if rel in targets:
                out.append("label L%d" % rel)
            if op == 0x02 and t == 1:
                s = "push %d" % (v if v < 0x80000000 else v - (1 << 32))
            elif op == 0x02 and t == 3:
                s = 'pushs "%s"' % string_at(strs, v)
            elif op == 0x02 and t == 2:
                s = "line %d" % v
            elif op == 0x00 and v == 1:
                s = "arg %d" % t
            elif op == 0x01 and v == 1:
                s = "ref %d" % t
            elif op == 0x10 and t == 0 and v == 0:
                s = "call %s" % funcs[aux]["name"]
            elif op in (0x0d, 0x0e) and v == 0:
                s = "%s %d @L%d" % ("jmp" if op == 0x0d else "jz", t, aux)
            elif op == 0x0b and t == 0x22 and v == 0:
                s = "eq"
            elif op in NAMES and t == 0 and v == 0:
                s = NAMES[op]
            else:
                s = "op %x %x %x" % (op, t, v)
            if op not in (0x10, 0x0d, 0x0e):
                if aux != carry:
                    s += " aux=%d" % aux
            carry = aux
            out.append("  %-40s # %d" % (s, rel))
        out.append("end_func")
        out.append("")
    open(dst, "w", encoding="utf-8").write("\n".join(out) + "\n")


def asm(src, dst):
    strings, natives, funcs = [], [], []
    cur = None
    for raw in open(src, encoding="utf-8"):
        line = raw.split("#", 1)[0].strip() if not raw.strip().startswith(("string", "pushs")) else raw.strip()
        if line.startswith("pushs") or line.startswith("string"):
            m = re.match(r'(\w+)\s+"(.*)"\s*(?:aux=(\d+))?\s*(?:#.*)?$', line)
            line = (m.group(1), m.group(2), m.group(3))
        if not line:
            continue
        if isinstance(line, tuple):
            kind, text, aux = line
            if kind == "string":
                strings.append(text)
            else:
                cur["code"].append(("pushs", text, int(aux) if aux else None))
            continue
        p = line.split()
        if p[0] == "native":
            natives.append((p[1], int(p[2]), [int(x) for x in p[3].split(",")]))
        elif p[0] == "func":
            cur = {"name": p[1], "rest": [int(x) for x in p[2].split(",")], "code": []}
            funcs.append(cur)
        elif p[0] == "end_func":
            cur = None
        elif p[0] == "label":
            cur["code"].append(("label", p[1], None))
        else:
            aux = None
            if p[-1].startswith("aux="):
                aux = int(p[-1][4:])
                p = p[:-1]
            cur["code"].append((p[0], p[1:], aux))
    # string table
    stab, soff = b"", {}
    for s in strings:
        soff[s] = len(stab)
        stab += s.encode("cp932") + b"\0"
    # function order: as in the original (code functions, then natives in the native list order) is kept by the .txt
    allf = [{"name": f["name"], "rest": f["rest"], "code": f["code"]} for f in funcs]
    for n, num, rest in natives:
        allf.append({"name": n, "rest": rest, "native": num})
    index = {f["name"]: i for i, f in enumerate(allf)}
    ins, carry = [], 0
    for f in allf:
        if "native" in f:
            continue
        f["start"] = len(ins)
        labels, n = {}, 0
        for kind, args, aux in f["code"]:
            if kind == "label":
                labels[args] = n
            else:
                n += 1
        for kind, args, aux in f["code"]:
            if kind == "label":
                continue
            if kind == "pushs":
                w = [2, 3, soff[args], None]
            elif kind == "push":
                w = [2, 1, int(args[0]) & 0xFFFFFFFF, None]
            elif kind == "line":
                w = [2, 2, int(args[0]), None]
            elif kind == "arg":
                w = [0, int(args[0]), 1, None]
            elif kind == "ref":
                w = [1, int(args[0]), 1, None]
            elif kind == "call":
                w = [0x10, 0, 0, index[args[0]]]
            elif kind in ("jz", "jmp"):
                tgt = args[1].lstrip("@")
                w = [0x0e if kind == "jz" else 0x0d, int(args[0]), 0, labels[tgt] if tgt in labels else int(tgt)]
            elif kind == "eq":
                w = [0x0b, 0x22, 0, None]
            elif kind in BY_NAME:
                w = [BY_NAME[kind], 0, 0, None]
            elif kind == "op":
                w = [int(args[0], 16), int(args[1], 16), int(args[2], 16), None]
            else:
                raise SystemExit("instrução desconhecida: %s %s" % (kind, args))
            if w[3] is None:
                w[3] = aux if aux is not None else carry
            carry = w[3]
            ins.append(w)
        f["len"] = len(ins) - f["start"]
    # the function table keeps the original order: the .txt lists natives after code functions, but the original
    # file had code functions first then natives (as dis printed them in table order) -> rebuild in that order
    table = b""
    for f in allf:
        name = f["name"].encode().ljust(32, b"\0")
        if "native" in f:
            w = [f["native"], 0] + f["rest"]
        else:
            w = [f["start"], f["len"]] + f["rest"]
        table += name + struct.pack("<28I", *w)
    out = struct.pack("<4I", 0x10, len(allf), len(ins), 0) + table
    out += b"".join(struct.pack("<4I", *w) for w in ins) + stab
    open(dst, "wb").write(out)


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("dis", "asm"):
        sys.exit(__doc__)
    (dis if sys.argv[1] == "dis" else asm)(sys.argv[2], sys.argv[3])
