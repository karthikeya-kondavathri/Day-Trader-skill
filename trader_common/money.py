"""Currency-safe Decimal helpers. There is intentionally no FX conversion."""

from decimal import Decimal, ROUND_HALF_UP, InvalidOperation


class MoneyError(ValueError):
    pass


def amount(value, currency):
    try:
        return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        raise MoneyError("invalid %s amount %r" % (currency, value))


def require_currency(document, currency, what="document"):
    actual = str((document or {}).get("currency") or currency).upper()
    if actual != currency:
        raise MoneyError("%s currency %s does not match %s" % (what, actual, currency))
    return actual
