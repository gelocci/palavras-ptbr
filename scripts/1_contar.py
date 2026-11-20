# 1_contar.py - junta as contagens dos corpora Leipzig (CC BY) por palavra
# Entrada: config.json -> fontes.corpora (formato Leipzig: id<TAB>palavra<TAB>contagem)
# Saida:   trabalho/contagem.tsv (chave, forma mais usada, ocorrencias, fracao em minuscula)
import json, os, re, sys
from collections import defaultdict

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(RAIZ, "config.json"), encoding="utf-8-sig"))
letras = re.compile(cfg["contagem"]["letras"])
trabalho = os.path.join(RAIZ, cfg["trabalho"])
os.makedirs(trabalho, exist_ok=True)

total = defaultdict(int)
formas = defaultdict(lambda: defaultdict(int))
for rel in cfg["fontes"]["corpora"]:
    caminho = os.path.join(RAIZ, rel)
    if not os.path.exists(caminho):
        sys.exit(f"arquivo nao encontrado: {rel} (veja o README, secao Fontes)")
    for linha in open(caminho, encoding="utf-8"):
        partes = linha.rstrip("\n").split("\t")
        if len(partes) != 3:
            continue
        palavra, n = partes[1], int(partes[2])
        chave = palavra.lower()
        if not letras.match(chave):
            continue
        total[chave] += n
        formas[chave][palavra] += n
    print(f"lido: {rel}")

saida = os.path.join(trabalho, "contagem.tsv")
with open(saida, "w", encoding="utf-8", newline="\n") as f:
    f.write("chave\tforma\tocorrencias\tminuscula\n")
    for chave in sorted(total, key=lambda k: -total[k]):
        n = total[chave]
        forma = max(formas[chave].items(), key=lambda t: t[1])[0]
        minuscula = formas[chave].get(chave, 0) / n
        f.write(f"{chave}\t{forma}\t{n}\t{minuscula:.3f}\n")

minimo = cfg["contagem"]["minimoOcorrencias"]
print(f"palavras distintas: {len(total)}")
print(f"com {minimo}+ ocorrencias: {sum(1 for n in total.values() if n >= minimo)}")
print(f"gravado: {cfg['trabalho']}/contagem.tsv")
