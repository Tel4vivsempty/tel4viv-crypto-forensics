import argparse
import json
import hashlib
from decimal import Decimal
from fractions import Fraction
from datetime import datetime
from pathlib import Path

VERSION = "0.2.0"

def fecha(valor):
    d = datetime.fromisoformat(valor)
    if d.utcoffset() is None:
        raise ValueError("ZONA_HORARIA_REQUERIDA")
    return d

def cambio(anterior, posterior):
    a = Decimal(str(anterior))
    b = Decimal(str(posterior))

    if not a.is_finite() or not b.is_finite():
        raise ValueError("VALOR_NO_FINITO")

    if a <= 0 or b < 0:
        raise ValueError("VALOR_INVALIDO")

    return (Fraction(b) / Fraction(a) - 1) * 100

def analizar(raw, esperado):
    actual = hashlib.sha256(raw).hexdigest()

    if actual != esperado.lower():
        raise ValueError("INTEGRIDAD_FALLIDA")

    caso = json.loads(raw)

    r = {
        "ecosistema": "TEL4VIVsempty",
        "herramienta": "KRYPTOS",
        "version": VERSION,
        "sha256": actual,
        "integridad": "OK",
        "fraude": "NO_DETERMINADO",
        "revision_humana": True,
        "accion_automatica": False,
        "publicacion": False
    }

    if not {"before", "after"} <= caso.keys():
        r["suficiencia"] = "INSUFICIENTE"
        return r

    a = caso["before"]
    b = caso["after"]

    if fecha(b["observed_at"]) <= fecha(a["observed_at"]):
        raise ValueError("CRONOLOGIA_INVALIDA")

    precio = cambio(a["price_usd"], b["price_usd"])
    liquidez = cambio(
        a["liquidity_usd"], b["liquidity_usd"]
    )

    alertas = []

    if abs(precio) >= 20:
        alertas.append("CAMBIO_EXTREMO_PRECIO")

    if liquidez <= -50:
        alertas.append("COLAPSO_LIQUIDEZ")

    r.update({
        "suficiencia": "COMPARACION_NUMERICA",
        "precio_cambio_pct_exacto": str(precio),
        "liquidez_cambio_pct_exacto": str(liquidez),
        "alertas": alertas,
        "autenticidad_fuente": "NO_DETERMINADA",
        "causalidad": "NO_DETERMINADA"
    })

    return r

def main():
    p = argparse.ArgumentParser(
        description="TEL4VIVsempty | KRYPTOS"
    )

    p.add_argument("--version", action="version", version=VERSION)
    p.add_argument("archivo", type=Path)
    p.add_argument("--sha256", required=True)
    args = p.parse_args()

    try:
        r = analizar(args.archivo.read_bytes(), args.sha256)
        print(json.dumps(r, indent=2))
    except (ValueError, OSError, KeyError, TypeError, ArithmeticError) as e:
        p.exit(1, f"ERROR: {e}\n")

if __name__ == "__main__":
    main()
