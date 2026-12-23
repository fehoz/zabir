# zabir loan schedules

`amortize.py` computes loan repayment and interest schedules (amortization tables) for fixed-rate loans paid monthly.

## The arithmetic

With principal `P`, `n` monthly payments and monthly rate `r` = annual percentage / 1200, the annuity payment is

```
payment = P * r / (1 - (1 + r)^-n)
```

or simply `P / n` when the rate is zero. Each month, interest is `balance * r` and the rest of the payment reduces the balance. Money is held as `Decimal` and rounded half-up to the cent every month. The last payment absorbs whatever rounding left over, which is why it can differ by a few cents.

With `--method linear`, the principal part is fixed at `P / n` instead, so payments start higher and fall.

## A full table

```
$ python3 amortize.py 12000 6 --months 12 --start 2027-01-31
```

```text
   # date            payment   interest    principal       balance
   1 2027-02-28      1032.80      60.00       972.80      11027.20
   2 2027-03-31      1032.80      55.14       977.66      10049.54
...
  12 2028-01-31      1032.78       5.14      1027.64          0.00
first payment 1032.80, 12 payments, interest 393.58, total paid 12393.58
```

(Rows 3 to 11 are omitted here.) `--start` is the date of the loan. Payments fall on the same day of each following month, or on its last day when the month is shorter.

## Comparing choices

`--summary` prints just the closing line. For 250000 at 4.5% over 25 years:

| Command ending | First payment | Payments | Interest |
|---|---:|---:|---:|
| `--summary` | 1389.58 | 300 | 166874.69 |
| `--extra 200 --summary` | 1589.58 | 239 | 128416.68 |
| `--method linear --summary` | 1770.83 | 300 | 141094.50 |

`--extra` is added to each month's principal. The regular payment is not recalculated; the loan just ends sooner.

## Using extra payments

Try a few values of `--extra` to see what an overpayment buys. In the table above, 200 more per month ends the loan 61 payments early and saves 38458.01 in interest. The final payment is only as large as the remaining balance plus that month's interest. Check whether your lender charges a fee for early repayment, which would reduce the saving.

## Spreadsheet export

`--csv` writes columns `n,date,payment,interest,principal,balance` to standard output. The date column is empty without `--start`. When given, `--csv` takes priority over `--summary`.

## Arguments

`principal` and `rate` are positional. Give the term as exactly one of `--years` or `--months`, from 1 to 1200 months. Negative or non-numeric amounts are rejected with exit status 2.

## Your lender may differ

This assumes interest charged monthly at one twelfth of the nominal annual rate. Many real loans accrue daily, compound on other intervals (Canadian mortgages, for one, are quoted with semi-annual compounding), change rate over time, or add fees and insurance. None of that is modelled, the start date changes no amounts, and the rate shown is not an APR. Use the output for planning and check figures against your loan agreement.
