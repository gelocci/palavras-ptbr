# 4_montar.py - aplica as decisoes e monta a lista final
# Entrada: trabalho/classificado.tsv, trabalho/validado.tsv, trabalho/contagem.tsv, decisoes/triagem.tsv
# Saida:   trabalho/lista.tsv (palavra, ocorrencias, nivel: correto | aceitavel)
import csv, json, os, re
from collections import Counter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(RAIZ, "config.json"), encoding="utf-8-sig"))
trabalho = os.path.join(RAIZ, cfg["trabalho"])
risada = re.compile(cfg["risada"])
limite_nome = cfg["nomes"]["fracaoMinusculaMaxima"]

def tabela(caminho):
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))

minuscula = {l["chave"]: float(l["minuscula"]) for l in tabela(os.path.join(trabalho, "validado.tsv"))}
contagem = {l["chave"]: int(l["ocorrencias"]) for l in tabela(os.path.join(trabalho, "contagem.tsv"))}
decisoes = {l["palavra"].lower(): (l["palavra"], l["decisao"]) for l in tabela(os.path.join(RAIZ, "decisoes", "triagem.tsv"))}

lista, pendentes, risadas = {}, [], 0
for l in tabela(os.path.join(trabalho, "classificado.tsv")):
    chave, forma, n, grupo = l["chave"], l["forma"], int(l["ocorrencias"]), l["grupo"]
    if risada.match(chave):
        risadas += 1; continue
    if grupo == "correto":
        lista[chave] = (chave if minuscula[chave] >= limite_nome else forma, n, "correto")
    elif grupo == "nome":
        lista[chave] = (forma, n, "correto")
    elif grupo == "nome_ingles":
        lista[chave] = (forma, n, "aceitavel")
    elif grupo == "triagem":
        if chave not in decisoes: pendentes.append(chave)
        elif decisoes[chave][1] in ("correto", "aceitavel"):
            lista[chave] = (chave, n, decisoes[chave][1])

# palavras decididas que nao vieram dos grupos (ex.: abaixo do corte de ocorrencias, como Locci)
for chave, (palavra, decisao) in decisoes.items():
    if decisao in ("correto", "aceitavel") and chave not in lista and not risada.match(chave):
        lista[chave] = (palavra, contagem.get(chave, 1), decisao)

final = sorted(lista.values(), key=lambda t: (-t[1], t[0]))
with open(os.path.join(trabalho, "lista.tsv"), "w", encoding="utf-8", newline="\n") as f:
    f.write("palavra\tocorrencias\tnivel\n")
    for p, n, nivel in final: f.write(f"{p}\t{n}\t{nivel}\n")

niveis = Counter(t[2] for t in final)
print(f"correto: {niveis['correto']} | aceitavel: {niveis['aceitavel']} | total: {len(final)}")
print(f"risadas removidas pela regra: {risadas}")
print(f"triagem sem decisao (pendentes): {len(pendentes)}" + (f" -> {', '.join(pendentes[:20])}" if pendentes else ""))
print(f"gravado: {cfg['trabalho']}/lista.tsv")
