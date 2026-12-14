"""CLI do nfse-checa-api: checar arquivos, exemplos, regras e servidor."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from .core.checa import MAX_NOTAS_LOTE, checar_lote
from .core.exemplos import EXEMPLOS
from .core.regras import catalogo
from .core.xmlseguro import MAX_XML_BYTES


def _ler_arquivos(caminhos: list[str]) -> list[tuple[str, bytes]]:
    notas: list[tuple[str, bytes]] = []
    for caminho in caminhos[:MAX_NOTAS_LOTE]:
        arquivo = Path(caminho)
        # Lê no máximo teto+1 bytes: arquivo gigante não entra na memória.
        with arquivo.open("rb") as fluxo:
            dados = fluxo.read(MAX_XML_BYTES + 1)
        notas.append((arquivo.name, dados))
    return notas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="nfse-checa-api",
        description="Confere NFS-e/DPS em lote (leiautes 1.01 e 1.02, NT 009).",
    )
    sub = parser.add_subparsers(dest="comando")
    p_checar = sub.add_parser("checar", help="confere arquivos XML de NFS-e/DPS")
    p_checar.add_argument("arquivos", nargs="+", help="arquivos .xml (até 100)")
    p_checar.add_argument("--data", default=None, help="data de referência AAAA-MM-DD")
    p_checar.add_argument("--json", action="store_true", help="saída em JSON")
    sub.add_parser("exemplos", help="confere os XMLs fictícios de exemplo")
    sub.add_parser("regras", help="lista o catálogo de regras com fonte e data")
    p_srv = sub.add_parser("servidor", help="sobe a API HTTP")
    p_srv.add_argument("--porta", type=int, default=8000)
    args = parser.parse_args(argv)

    if args.comando == "checar":
        try:
            referencia = date.fromisoformat(args.data) if args.data else date.today()
            notas = _ler_arquivos(args.arquivos)
        except (OSError, ValueError) as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            return 2
        if len(args.arquivos) > MAX_NOTAS_LOTE:
            print(
                f"Aviso: lote limitado às primeiras {MAX_NOTAS_LOTE} notas.",
                file=sys.stderr,
            )
        relatorio = checar_lote(notas, referencia=referencia)
        if args.json:
            print(json.dumps(relatorio, ensure_ascii=False, indent=2))
        else:
            for resultado in relatorio["resultados"]:
                print(
                    f"{resultado['nome']}: {resultado['veredito']} (leiaute {resultado['leiaute']})"
                )
                for achado in resultado["achados"]:
                    print(
                        f"  [{achado['severidade']}] {achado['regra']} "
                        f"{achado['campo']}: {achado['mensagem']}"
                    )
                    print(f"      corrigir: {achado['corrigir']}")
            print(json.dumps(relatorio["resumo"], ensure_ascii=False))
        return 0
    if args.comando == "exemplos":
        relatorio = checar_lote(
            [(e["nome"], e["xml"]) for e in EXEMPLOS], referencia=date(2026, 12, 14)
        )
        print("Exemplos FICTÍCIOS (referência 2026-12-14):")
        for resultado in relatorio["resultados"]:
            print(f"{resultado['nome']}: {resultado['veredito']} (leiaute {resultado['leiaute']})")
        print(json.dumps(relatorio["resumo"], ensure_ascii=False))
        return 0
    if args.comando == "regras":
        for item in catalogo()["regras"]:
            print(f"{item['id']} {item['titulo']}")
            print(f"  {item['descricao']}")
            print(f"  fonte: {item['fonte']} (regra de {item['data_regra']})")
        return 0
    if args.comando == "servidor":
        import uvicorn

        uvicorn.run("nfse_checa.app:create_app", factory=True, host="127.0.0.1", port=args.porta)
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
