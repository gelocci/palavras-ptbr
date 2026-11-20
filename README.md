# palavras-ptbr

Lista de palavras do português do Brasil com frequência de uso, feita para teclados (sugestão e correção de palavras).

Não é um dicionário com significados: é uma **lista de palavras**, cada uma com a **frequência** com que aparece em textos reais e um **nível** (correto ou aceitável).

## Números (versão 1)

| Nível | Palavras | O que é |
|---|---|---|
| correto | 103.148 | Português dentro da norma, incluindo nomes, marcas e siglas (Brasil, WhatsApp, Pix, RS) |
| aceitável | 1.441 | Estrangeirismos, gírias e abreviações de uso comum (streaming, look, hj, tbm) |
| **total** | **104.589** | |

- Grafia atual (Acordo Ortográfico): nada de *idéia*, *vôo* ou *freqüente*.
- Português do Brasil: formas de Portugal (*género*, *acção*, *facto*) ficaram de fora.
- As 10 mil palavras mais usadas cobrem cerca de 94% de tudo que se escreve; as 50 mil, 99,6%.

## Os dois níveis

- **correto** — o teclado pode sugerir e também **corrigir para** essas palavras.
- **aceitável** — o teclado sugere, mas **nunca corrige** uma palavra digitada para elas (assim *lool* não vira *look* sem querer).

Risadas (*kkk*, *haha*, *rsrs*, *hehe*) não estão na lista: o teclado deve reconhecê-las por padrão. O padrão está em `config.json` (`risada`).

## Arquivos

| Arquivo | Formato |
|---|---|
| `saida/ptbr.tsv` | `palavra<TAB>freq<TAB>nivel`, em UTF-8, da mais usada para a menos usada |
| `saida/main_pt_BR.combined` | Formato de lista do AOSP (teclado do Android e compatíveis, como o HeliBoard) |

A frequência vai de 1 a 255, em escala logarítmica (*de* = 255, *casa* = 183, *ziguezague* = 47).

## Como gerar de novo

1. **Fontes** (ficam em `fontes/`, fora do Git):
   - Baixe na [Leipzig Corpora Collection](https://wortschatz.uni-leipzig.de/en/download/Portuguese) os corpora **Newscrawl 2011 Brazil 1M** e **News 2024 1M**, descompacte e copie os arquivos `*-words.txt` para `fontes/`.
   - Baixe o VERO (`pt_BR.dic` e `pt_BR.aff`) do [repositório de dicionários do LibreOffice](https://github.com/LibreOffice/dictionaries/tree/master/pt_BR) para `fontes/vero/`.
2. **Ambiente:** `python -m venv .venv` e `.venv/Scripts/python -m pip install -r requirements.txt`
3. **Scripts, em ordem:**

| Script | O que faz |
|---|---|
| `1_contar.py` | Junta as contagens dos corpora |
| `2_validar.py` | Confere a grafia no VERO |
| `3_classificar.py` | Aplica as regras automáticas (`regras.json`) |
| `4_montar.py` | Aplica as decisões da triagem (`decisoes/triagem.tsv`) |
| `5_exportar.py` | Gera os arquivos de `saida/` |

Cortes e parâmetros ficam em `config.json`; regras da língua em `regras.json`; decisões humanas em `decisoes/`. Nenhum valor fica fixo no código.

## Como contribuir

Encontrou uma palavra que falta, sobra ou está no nível errado? Abra uma *issue* ou envie uma alteração em `decisoes/triagem.tsv` (`palavra<TAB>correto|aceitavel|sai`).

## Licença

- Lista de palavras: [CC BY 4.0](LICENSE) — use à vontade, inclusive comercialmente, dando o crédito: *palavras-ptbr, por Gerson Locci, com dados da Leipzig Corpora Collection*.
- Scripts: [MIT](LICENSE-scripts).

Veja [CREDITOS.md](CREDITOS.md).
