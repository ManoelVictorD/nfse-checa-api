"""Fuzzing (A46): XML arbitrário nunca pode quebrar nem expandir entidade."""

import sys
from datetime import date

import atheris

sys.path.insert(0, "src")

from nfse_checa.core.checa import checar_xml  # noqa: E402
from nfse_checa.core.xmlseguro import XmlInvalido, parse_xml_seguro  # noqa: E402


def testar(dados: bytes) -> None:
    resultado = checar_xml(dados[:300_000], referencia=date(2026, 12, 14))
    assert resultado["veredito"] in (
        "conforme",
        "conforme_com_alertas",
        "desconforme",
        "invalida",
    )
    try:
        raiz = parse_xml_seguro(dados[:300_000])
        assert raiz is not None
    except XmlInvalido:
        pass  # XML recusado pelo parser seguro: desfecho esperado do fuzz


if __name__ == "__main__":
    atheris.Setup(sys.argv, testar)
    atheris.Fuzz()
