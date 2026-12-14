"""Catálogo de regras da conferência — cada achado cita fonte e data.

As regras traduzem o que mudou na NFS-e nacional com a Nota Técnica
nº 009 (leiaute 1.02): grupo de IBS/CBS, CST/cClassTrib/cIndOp, campos do
Simples Nacional, locação/condomínio e a nova chave. O catálogo é dado,
não código espalhado: a API o expõe em ``GET /v1/regras`` para o contador
conferir de onde veio cada apontamento.

Honestidade de escopo: isto é uma conferência de presença e coerência dos
campos, não a validação oficial de schema (XSD) nem as regras de negócio
completas da Sefin Nacional/ADN. Nota "conforme" aqui ainda pode ser
recusada lá por regra que esta API não cobre — e o veredito diz isso.
"""

from __future__ import annotations

FONTE_NT009 = (
    "Nota Técnica SE/CGNFS-e nº 009, versão 1.02 (Ato Técnico Conjunto "
    "nº 13, publicado em 02/12/2026; releases 1–3 em produção em "
    "07–08/12/2026, release 4 — Simples Nacional — prevista para "
    "24/12/2026; adequação recomendada até 01/01/2027)"
)
FONTE_LEIAUTE = (
    "Leiautes da NFS-e de padrão nacional (DPS 1.01 em transição e "
    "DPS 1.02 da NT 009, em endpoints novos da Sefin Nacional/ADN)"
)
FONTE_GERAL = "Estrutura da NFS-e/DPS de padrão nacional (campos de identificação e valores)"

DATA_REGRAS = "2026-12-14"
ADEQUACAO_ATE = "2027-01-01"

# CST que dispensam o grupo de tributação do IBS/CBS (NT 009, item 2.16):
# 400 isenção, 410 imunidade/não incidência, 820 tributação em documento
# específico. Nesses casos o grupo NÃO deve ser informado.
CST_SEM_GRUPO = frozenset({"400", "410", "820"})

# opSimpNac: 1 não optante; 2 optante MEI; 3 optante ME/EPP;
# 4 optante pendente (novo na NT 009).
OP_SIMP_OPTANTE = frozenset({"2", "3", "4"})

REGRAS: list[dict[str, str]] = [
    {
        "id": "NFSE001",
        "titulo": "Grupo de IBS/CBS ausente",
        "descricao": (
            "A nota não traz CST/cClassTrib nem o grupo gIBSCBS. Até "
            "31/12/2026 ela não é recusada por isso, mas já é tratada como "
            "desconformidade; a adequação vence em 01/01/2027."
        ),
        "fonte": FONTE_NT009,
    },
    {
        "id": "NFSE002",
        "titulo": "CST do IBS/CBS ausente",
        "descricao": "Há grupo de IBS/CBS (ou leiaute 1.02), mas falta o CST.",
        "fonte": FONTE_NT009,
    },
    {
        "id": "NFSE003",
        "titulo": "cClassTrib ausente",
        "descricao": "Falta o código de classificação tributária (cClassTrib).",
        "fonte": FONTE_NT009,
    },
    {
        "id": "NFSE004",
        "titulo": "cIndOp ausente",
        "descricao": (
            "Falta o indicador de operação (cIndOp, Anexo VII da NT 009), "
            "exigido quando há tributação de IBS/CBS a informar."
        ),
        "fonte": FONTE_NT009,
    },
    {
        "id": "NFSE005",
        "titulo": "Grupo de IBS/CBS presente com CST que o dispensa",
        "descricao": (
            "CST 400 (isenção), 410 (imunidade/não incidência) ou 820 "
            "(documento específico) não deve trazer o grupo gIBSCBS — "
            "a nota é recusada por isso."
        ),
        "fonte": FONTE_NT009,
    },
    {
        "id": "NFSE006",
        "titulo": "Formato de CST/cClassTrib/cIndOp fora do esperado",
        "descricao": (
            "CST tem 3 dígitos; cClassTrib e cIndOp são códigos numéricos "
            "de 6 dígitos nas tabelas da NT 009."
        ),
        "fonte": FONTE_NT009,
    },
    {
        "id": "NFSE007",
        "titulo": "Valores de IBS/CBS ausentes no grupo",
        "descricao": "O grupo gIBSCBS existe, mas sem vIBS e/ou vCBS informados.",
        "fonte": FONTE_NT009,
    },
    {
        "id": "NFSE008",
        "titulo": "Optante do Simples sem os campos novos",
        "descricao": (
            "Prestador optante (opSimpNac 2, 3 ou 4) sem regApIBSCBSSN "
            "e/ou cAtvSN — campos do release 4 da NT 009 (24/12/2026)."
        ),
        "fonte": FONTE_NT009,
    },
    {
        "id": "NFSE009",
        "titulo": "Campo do Simples fora da faixa",
        "descricao": ("regApIBSCBSSN aceita 1, 2 ou 3; cAtvSN aceita 7 a 14 e 90."),
        "fonte": FONTE_NT009,
    },
    {
        "id": "NFSE010",
        "titulo": "Locação/condomínio sem o grupo correspondente",
        "descricao": (
            "Serviço de locação/condomínio (fatos geradores novos, ex.: "
            "99.02 a 99.05) sem grupo de locação/imóvel/condomínio, ou "
            "grupo presente e vazio."
        ),
        "fonte": FONTE_NT009,
    },
    {
        "id": "NFSE011",
        "titulo": "Chave/identificador ausente ou incomum",
        "descricao": (
            "Falta o Id da NFS-e/DPS ou ele foge do formato esperado. No "
            "leiaute 1.02 a chave passa a incluir a série da DPS (que pode "
            "ser alfanumérica) e tem 53 posições."
        ),
        "fonte": FONTE_NT009,
    },
    {
        "id": "NFSE012",
        "titulo": "CNPJ/CPF do prestador inválido",
        "descricao": "Documento do prestador ausente ou com dígito verificador errado.",
        "fonte": FONTE_GERAL,
    },
    {
        "id": "NFSE013",
        "titulo": "Valor do serviço ausente ou não positivo",
        "descricao": "vServ/vLiq ausente, ilegível ou menor ou igual a zero.",
        "fonte": FONTE_GERAL,
    },
    {
        "id": "NFSE014",
        "titulo": "Data de emissão/competência ausente, inválida ou futura",
        "descricao": "dhEmi/dCompet ausente, ilegível ou depois da data de referência.",
        "fonte": FONTE_GERAL,
    },
    {
        "id": "NFSE015",
        "titulo": "Código de município fora do formato",
        "descricao": "Código IBGE do município (cLocEmi/cMun) sem 7 dígitos.",
        "fonte": FONTE_GERAL,
    },
    {
        "id": "NFSE016",
        "titulo": "Nota duplicada no lote",
        "descricao": "A mesma chave/identificador aparece mais de uma vez no lote.",
        "fonte": FONTE_GERAL,
    },
    {
        "id": "NFSE017",
        "titulo": "Documento não reconhecido como NFS-e/DPS",
        "descricao": "O XML não traz infNFSe nem infDPS — pode ser outro documento.",
        "fonte": FONTE_LEIAUTE,
    },
    {
        "id": "NFSE018",
        "titulo": "Leiaute antigo (1.01 ou anterior) em transição",
        "descricao": (
            "Os endpoints do leiaute 1.01 seguem em paralelo durante a "
            "transição, mas os sistemas devem estar adequados ao 1.02 "
            "até 01/01/2027."
        ),
        "fonte": FONTE_NT009,
    },
    {
        "id": "NFSE019",
        "titulo": "verCalcIBSCBS ausente",
        "descricao": (
            "Há grupo de IBS/CBS, mas falta a versão do cálculo "
            "(verCalcIBSCBS), campo novo da NT 009."
        ),
        "fonte": FONTE_NT009,
    },
    {
        "id": "NFSE020",
        "titulo": "Tomador sem identificação",
        "descricao": (
            "Nenhum CNPJ/CPF do tomador foi encontrado. Pode ser "
            "consumidor final não identificado — confira se é o caso."
        ),
        "fonte": FONTE_GERAL,
    },
]

_REGRAS_POR_ID = {regra["id"]: regra for regra in REGRAS}


def regra(regra_id: str) -> dict[str, str]:
    return _REGRAS_POR_ID[regra_id]


def catalogo() -> dict:
    return {
        "versao_regras": DATA_REGRAS,
        "adequacao_ate": ADEQUACAO_ATE,
        "quantidade": len(REGRAS),
        "regras": [{**item, "data_regra": DATA_REGRAS} for item in REGRAS],
        "aviso": (
            "Conferência de presença e coerência dos campos da NT 009 — "
            "não substitui a validação oficial de schema (XSD) nem as "
            "regras de negócio da Sefin Nacional/ADN."
        ),
    }
