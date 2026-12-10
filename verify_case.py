import json
from decimal import Decimal as D
from datetime import datetime
from pathlib import Path

case = json.loads(
    Path(__file__).with_name("case.json").read_text()
)

a = case["before"]
b = case["after"]

def change(key):
    old = D(str(a[key]))
    new = D(str(b[key]))

    if not old.is_finite() or not new.is_finite():
        raise ValueError("INVALID_VALUE")

    if old <= 0 or new < 0:
        raise ValueError("INVALID_VALUE")

    return (new/old-1)*100

price = change("price_usd")
liquidity = change("liquidity_usd")

elapsed = (
    datetime.fromisoformat(b["observed_at"])
    - datetime.fromisoformat(a["observed_at"])
).total_seconds()

if elapsed <= 0:
    raise ValueError("INVALID_CHRONOLOGY")

alerts = []

if abs(price) >= 20:
    alerts.append("EXTREME_PRICE_CHANGE")

if liquidity <= -50:
    alerts.append("LIQUIDITY_COLLAPSE")

print("TEL4VIV CRYPTO FORENSICS")
print("CASE:", case["case"])
print("POOL:", case["pool_id"])
print("SECONDS:", elapsed)
print("PRICE CHANGE:", round(price,6), "%")
print("LIQUIDITY CHANGE:", round(liquidity,6), "%")
print("ALERTS:", alerts)
print("FRAUD_CONFIRMED: FALSE")
print("DECISION: HUMAN_REVIEW")
