"""Part numbers of OEM A, such as DEMO-0016-7. The last digit is the sum of the others, modulo 10."""

from ecu_smoke.errors import CheckFailed


def check(ctx, did: int) -> str:
    """Called by the step `python.run`, on the bench. What it returns is in the report."""
    answer = ctx.bench.uds.request(bytes([0x22, *did.to_bytes(2)]))
    if answer is None or answer.data[0] != 0x62:
        raise CheckFailed(f"no part number: {answer or 'no answer'}")
    text = answer.data[3:].decode("ascii", errors="replace")
    number, _, last = text.rpartition("-")
    wanted = str(sum(int(sign) for sign in number if sign.isdigit()) % 10)
    if last != wanted:
        raise CheckFailed(f"{text!r} ends with {last!r}, but its check digit is {wanted}")
    return text
