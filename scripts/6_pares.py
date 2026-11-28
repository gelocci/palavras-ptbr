# 6_pares.py - pares de palavras seguidas ("bom" -> "dia"), para o teclado sugerir a proxima palavra
# Entrada: config.json -> pares.corpora (formato Leipzig: o -words.txt e o -co_n.txt de cada corpus)
#          saida/ptbr.tsv (a lista final: so entram pares de palavras que estao nela)
# Saida:   saida/pares.tsv (anterior em minusculas, seguinte como esta na lista, peso 1-255)
# O -co_n.txt traz, para cada par de vizinhas na ordem de leitura: id da primeira, id da segunda,
# quantas vezes apareceram juntas e uma medida de significancia (nao usada).
# Peso = chance de a seguinte vir depois da anterior (vezes do par / vezes da anterior),
# em escala de raiz: "probabilidadeMaxima" ou mais vale 255.
import csv, json, math, os, sys
from collections import defaultdict

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(RAIZ, "config.json"), encoding="utf-8-sig"))
par_cfg, esc = cfg["pares"], cfg["escala"]
sozinhas = set(par_cfg["letrasSozinhas"])

# A lista final: chave em minusculas -> forma da lista (a primeira, que e a mais frequente).
lista = {}
with open(os.path.join(RAIZ, cfg["saida"]["keyboard"]), encoding="utf-8", newline="") as f:
    for linha in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
        lista.setdefault(linha["palavra"].lower(), linha["palavra"])

def aceita(chave):
    return chave in lista and (len(chave) > 1 or chave in sozinhas)

vezes = defaultdict(int)                        # quantas vezes cada palavra aparece (para a chance)
pares = defaultdict(int)                        # (anterior, seguinte) -> vezes juntas
for corpus in par_cfg["corpora"]:
    for rel in (corpus["palavras"], corpus["pares"]):
        if not os.path.exists(os.path.join(RAIZ, rel)):
            sys.exit(f"arquivo nao encontrado: {rel} (veja o README, secao Fontes)")
    ids = {}
    for linha in open(os.path.join(RAIZ, corpus["palavras"]), encoding="utf-8"):
        partes = linha.rstrip("\n").split("\t")
        if len(partes) != 3:
            continue
        chave = partes[1].lower()
        ids[partes[0]] = chave
        vezes[chave] += int(partes[2])
    for linha in open(os.path.join(RAIZ, corpus["pares"]), encoding="utf-8"):
        partes = linha.rstrip("\n").split("\t")
        if len(partes) < 3:
            continue
        a, b = ids.get(partes[0]), ids.get(partes[1])
        if a is None or b is None or a == b or not aceita(a) or not aceita(b):
            continue
        pares[(a, b)] += int(partes[2])
    print(f"lido: {corpus['pares']}")

por_anterior = defaultdict(list)
for (a, b), n in pares.items():
    if n >= par_cfg["minimoOcorrencias"]:
        por_anterior[a].append((n, b))

def peso(chance):
    return max(esc["minima"], min(esc["maxima"], round(esc["maxima"] * math.sqrt(chance / par_cfg["probabilidadeMaxima"]))))

saida = []
for a in sorted(por_anterior):
    melhores = sorted(por_anterior[a], key=lambda x: (-x[0], x[1]))[:par_cfg["porPalavra"]]
    for n, b in melhores:
        saida.append((a, lista[b], peso(n / vezes[a])))

caminho = os.path.join(RAIZ, cfg["saida"]["pares"])
os.makedirs(os.path.dirname(caminho), exist_ok=True)
with open(caminho, "w", encoding="utf-8", newline="\n") as f:
    f.write("anterior\tseguinte\tpeso\n")
    for a, b, p in saida:
        f.write(f"{a}\t{b}\t{p}\n")
print(f"gravado: {cfg['saida']['pares']} ({len(saida)} pares, {len(por_anterior)} palavras)")

print("amostra:")
amostra = defaultdict(list)
for a, b, p in saida:
    amostra[a].append(f"{b} {p}")
for a in ("bom", "boa", "muito", "obrigado", "tudo", "eu", "vou", "feliz", "qual"):
    print(f"  {a:9s} -> {', '.join(amostra[a])}")
