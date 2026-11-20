# 5_exportar.py - gera os arquivos de saida a partir da lista final
# Entrada: trabalho/lista.tsv, config.json
# Saida:   saida/ptbr.tsv               (Keyboard: palavra, freq 1-255, nivel)
#          saida/main_pt_BR.combined    (formato AOSP, para teclados compativeis)
import csv, json, math, os, time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(RAIZ, "config.json"), encoding="utf-8-sig"))
trabalho = os.path.join(RAIZ, cfg["trabalho"])
esc, sai = cfg["escala"], cfg["saida"]

with open(os.path.join(trabalho, "lista.tsv"), encoding="utf-8", newline="") as f:
    lista = [(l["palavra"], int(l["ocorrencias"]), l["nivel"]) for l in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)]

maior = max(n for _, n, _ in lista)
def escala(n):                                  # logaritmica: comprime 1..maior em minima..maxima
    return max(esc["minima"], round(esc["maxima"] * math.log(n) / math.log(maior)))

caminho = os.path.join(RAIZ, sai["keyboard"])
os.makedirs(os.path.dirname(caminho), exist_ok=True)
with open(caminho, "w", encoding="utf-8", newline="\n") as f:
    f.write("palavra\tfreq\tnivel\n")
    for p, n, nivel in lista: f.write(f"{p}\t{escala(n)}\t{nivel}\n")
print(f"gravado: {sai['keyboard']} ({len(lista)} palavras)")

cab = dict(sai["aospCabecalho"]); cab["date"] = int(time.time())
ordem = ("dictionary", "locale", "description", "date", "version")
with open(os.path.join(RAIZ, sai["aosp"]), "w", encoding="utf-8", newline="\n") as f:
    f.write(",".join(f"{k}={cab[k]}" for k in ordem) + "\n")
    for p, n, nivel in lista:
        e = escala(n)
        f.write(f" word={p},f={e},flags=,originalFreq={e}\n")
print(f"gravado: {sai['aosp']}")

print("amostra:")
for p, n, nivel in lista:
    if p in ("de", "casa", "Bolsonaro", "streaming", "ziguezague", "Locci"):
        print(f"  {p:12s} {n:>9} vezes -> {escala(n):>3}  {nivel}")
