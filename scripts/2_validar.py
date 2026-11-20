# 2_validar.py - confere a grafia de cada palavra no VERO (Hunspell pt-BR)
# O VERO serve so como conferencia: nada da lista dele e copiado.
# Entrada: trabalho/contagem.tsv
# Saida:   trabalho/validado.tsv (mesmas colunas + vero: 1 reconhece, 0 nao reconhece)
import json, os, time
from spylls.hunspell import Dictionary

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(RAIZ, "config.json"), encoding="utf-8-sig"))
trabalho = os.path.join(RAIZ, cfg["trabalho"])
minimo = cfg["contagem"]["minimoOcorrencias"]
vero = Dictionary.from_files(os.path.join(RAIZ, cfg["fontes"]["vero"]))

entrada = open(os.path.join(trabalho, "contagem.tsv"), encoding="utf-8")
cabecalho = next(entrada).rstrip("\n")
saida = open(os.path.join(trabalho, "validado.tsv"), "w", encoding="utf-8", newline="\n")
saida.write(cabecalho + "\tvero\n")

inicio, feitas, reconhecidas = time.time(), 0, 0
for linha in entrada:
    chave, forma, n, minuscula = linha.rstrip("\n").split("\t")
    if int(n) < minimo:
        break                                   # contagem.tsv vem ordenado, o resto e menor
    ok = vero.lookup(chave) or vero.lookup(forma)
    reconhecidas += ok
    saida.write(f"{chave}\t{forma}\t{n}\t{minuscula}\t{int(ok)}\n")
    feitas += 1
    if feitas % 20000 == 0:
        print(f"  {feitas} conferidas ({time.time() - inicio:.0f}s)", flush=True)
saida.close()

print(f"conferidas: {feitas} | VERO reconhece: {reconhecidas} | nao reconhece: {feitas - reconhecidas}")
print(f"tempo: {time.time() - inicio:.0f}s | gravado: {cfg['trabalho']}/validado.tsv")
