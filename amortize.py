#!/usr/bin/env python3
"""zabir: loan repayment and interest schedules."""
import argparse
import csv
import datetime as dt
import sys
from calendar import monthrange
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENT = Decimal("0.01")


def money(x):
    return x.quantize(CENT, rounding=ROUND_HALF_UP)


def add_months(date, n):
    year, month = divmod(date.month - 1 + n, 12)
    year += date.year
    return dt.date(year, month + 1, min(date.day, monthrange(year, month + 1)[1]))


def payment_for(principal, rate, periods):
    """Level annuity payment at periodic rate, rounded to cents."""
    if rate == 0:
        return money(principal / periods)
    return money(principal * rate / (1 - (1 + rate) ** -periods))


def schedule(principal, annual_percent, months, extra=Decimal(0), method="annuity", start=None):
    rate = annual_percent / Decimal(1200)
    level = payment_for(principal, rate, months)
    slice_ = money(principal / months)
    balance = principal
    for n in range(1, months + 1):
        interest = money(balance * rate)
        base = level - interest if method == "annuity" else slice_
        if base <= 0:
            raise ValueError("payment does not cover the interest")
        repaid = min(balance, base + extra)
        if n == months:
            repaid = balance  # final payment absorbs rounding
        balance -= repaid
        yield {"n": n, "date": add_months(start, n).isoformat() if start else "",
               "payment": repaid + interest, "interest": interest, "principal": repaid, "balance": balance}
        if balance == 0:
            return


def decimal_arg(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"not a number: {text}") from None
    if not value.is_finite() or value < 0:
        raise argparse.ArgumentTypeError("must be zero or more")
    return value


def main():
    ap = argparse.ArgumentParser(prog="amortize.py", description="Compute loan repayment and interest schedules.")
    ap.add_argument("principal", type=decimal_arg)
    ap.add_argument("rate", type=decimal_arg, help="nominal annual interest, percent")
    term = ap.add_mutually_exclusive_group(required=True)
    term.add_argument("--years", type=int)
    term.add_argument("--months", type=int)
    ap.add_argument("--method", choices=["annuity", "linear"], default="annuity")
    ap.add_argument("--extra", type=decimal_arg, default=Decimal(0), help="extra repaid each month")
    ap.add_argument("--start", type=dt.date.fromisoformat, help="loan date; payments follow monthly")
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--csv", action="store_true")
    args = ap.parse_args()
    months = args.months if args.months is not None else args.years * 12
    principal = money(args.principal)
    if principal <= 0 or not 0 < months <= 1200:
        ap.error("principal must be positive and the term 1 to 1200 months")
    try:
        rows = list(schedule(principal, args.rate, months, money(args.extra), args.method, args.start))
    except (ValueError, ArithmeticError) as exc:
        sys.exit(f"error: {exc}")
    interest = sum(r["interest"] for r in rows)
    if args.csv:
        writer = csv.DictWriter(sys.stdout, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return
    if not args.summary:
        print(f"{'#':>4} {'date':<10} {'payment':>12} {'interest':>10} {'principal':>12} {'balance':>13}")
        for r in rows:
            print(f"{r['n']:>4} {r['date']:<10} {r['payment']:>12} {r['interest']:>10} "
                  f"{r['principal']:>12} {r['balance']:>13}")
    print(f"first payment {rows[0]['payment']}, {len(rows)} payments, "
          f"interest {interest}, total paid {principal + interest}")


if __name__ == "__main__":
    main()
