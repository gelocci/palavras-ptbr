# 3_classificar.py - separa as palavras em grupos, com regras automaticas
# Entrada: trabalho/validado.tsv, config.json, regras.json, VERO
# Saida:   trabalho/classificado.tsv (chave, forma, ocorrencias, grupo, correcao)
# Grupos:  correto       VERO reconhece (palavras e nomes)
#          nome          nome/marca/sigla que o VERO nao conhece, com o minimo de ocorrencias
#          nome_ingles   palavra comum em ingles com inicial maiuscula (vira aceitavel)
#          antiga        grafia antiga (sai)          portugal   forma de Portugal (sai)
#          sem_acento    falta acento (sai)           triagem    decisao humana (decisoes/triagem.tsv)
#          fora          nao entra nesta versao (pouca ocorrencia ou caso misto)
import json, os, re, unicodedata
from spylls.hunspell import Dictionary
from wordfreq import zipf_frequency

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(RAIZ, "config.json"), encoding="utf-8-sig"))
reg = json.load(open(os.path.join(RAIZ, "regras.json"), encoding="utf-8-sig"))
trabalho = os.path.join(RAIZ, cfg["trabalho"])
vero = Dictionary.from_files(os.path.join(RAIZ, cfg["fontes"]["vero"]))

linhas = []
for i, linha in enumerate(open(os.path.join(trabalho, "validado.tsv"), encoding="utf-8")):
    if i == 0: continue
    chave, forma, n, minuscula, ok = linha.rstrip("\n").split("\t")
    linhas.append((chave, forma, int(n), float(minuscula), ok == "1"))

limite_nome = cfg["nomes"]["fracaoMinusculaMaxima"]
aprovadas = {c: n for c, f, n, m, ok in linhas if ok and m >= limite_nome}
def valida(w): return w in aprovadas or vero.lookup(w)
def sem_marcas(w): return "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn")
por_base = {}
for w, n in aprovadas.items():
    b = sem_marcas(w)
    if b not in por_base or n > aprovadas[por_base[b]]: por_base[b] = w

ga, pt = reg["grafiaAntiga"], reg["portugal"]
def antiga(w):
    for a, b in ga["trocas"]:
        if a in w and valida(w.replace(a, b)): return w.replace(a, b)
    if "-" in w:
        junto = w.replace("-", "")
        if valida(junto): return junto
        partes = w.split("-")
        if len(partes) >= 3 and all(p in ga["ligacoesHifen"] for p in partes[1:-1]) and all(valida(p) for p in partes):
            return " ".join(partes)
        a, b = w.split("-", 1)
        for d in ga["dobraAposHifen"]:
            if b.startswith(d) and valida(a + d + b): return a + d + b
    for pre in ga["prefixos"]:
        if w.startswith(pre) and len(w) > len(pre) + 2 and valida(pre + "-" + w[len(pre):]): return pre + "-" + w[len(pre):]
    base = w[:-1] if w.endswith("s") else w
    if base in ga["diferencial"]: return ga["diferencial"][base] + w[len(base):]
    return None
def portugal(w):
    for a, b in pt["trocas"]:
        if a in w and valida(w.replace(a, b)): return w.replace(a, b)
    for a, b in pt["insereP"]:
        for m in re.finditer(a, w):
            c = w[:m.start()] + b + w[m.end():]
            if valida(c): return c
    if w in pt["especiais"] and valida(pt["especiais"][w]): return pt["especiais"][w]
    for a, b in pt["sufixos"]:
        if w.endswith(a) and valida(w[:-len(a)] + b): return w[:-len(a)] + b
    return None
def sem_acento(w):
    c = por_base.get(sem_marcas(w))
    return c if c and c != w and sem_marcas(w) == w else None
def nome_antigo(w):
    for a, b in reg["nomes"]["trocasAntigas"]:
        if a in w and valida(w.replace(a, b)): return w.replace(a, b)
    return None

cn, ct = cfg["nomes"], cfg["triagem"]
saida = []
for chave, forma, n, m, ok in linhas:
    grupo, corr = "fora", ""
    if ok:
        grupo = "correto"
    elif m > ct["fracaoMinusculaMinima"]:
        for g, regra in (("antiga", antiga), ("portugal", portugal), ("sem_acento", sem_acento)):
            corr = regra(chave) or ""
            if corr: grupo = g; break
        else: grupo = "triagem"
    elif m < limite_nome and n >= cn["minimoOcorrencias"]:
        en, ptz = zipf_frequency(chave, "en"), zipf_frequency(chave, "pt")
        if not forma.isupper() and (en >= cn["inglesZipfForte"] or (en >= cn["inglesZipfFraco"] and ptz < cn["portuguesZipfMaximo"])):
            grupo = "nome_ingles"
        else:
            corr = nome_antigo(chave) or ""
            grupo = "antiga" if corr else "nome"
    saida.append((chave, forma, n, grupo, corr))

with open(os.path.join(trabalho, "classificado.tsv"), "w", encoding="utf-8", newline="\n") as f:
    f.write("chave\tforma\tocorrencias\tgrupo\tcorrecao\n")
    for t in saida: f.write("\t".join(map(str, t)) + "\n")
from collections import Counter
for g, q in sorted(Counter(t[3] for t in saida).items()): print(f"  {g:12s} {q}")
print(f"gravado: {cfg['trabalho']}/classificado.tsv")
