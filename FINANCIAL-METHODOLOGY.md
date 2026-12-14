# Financial methodology

Amounts are finite Decimal values, serialized as strings. Currency, period and cost basis must match before aggregation. Credits and refunds are negative adjustments, not negative usage. Duplicate IDs with changed content are errors. Rounding occurs at reporting boundaries using ROUND_HALF_UP.

Net monthly savings = baseline minus optimized recurring cost minus incremental recurring operating costs. First-year benefit = 12 × net monthly savings minus acquisition and implementation costs. ROI = first-year benefit / upfront cost × 100 only when upfront cost is positive. Payback exists only for positive net savings. Zero upfront cost is disclosed, not divided by.

Synthetic fixtures and synthetic pricing must retain provenance through every report. Coverage measures supported estimated dimensions, not the percentage of an unknown total bill. Missing usage or price cannot pass a financial gate.

## Shared costs and credits

Round the total once to cents, half up. Allocate whole cents in proportion to nonnegative weights. Distribute any remaining cents in descending order of fractional remainder, breaking ties by ascending key. Credits reverse the same allocation. A zero weight receives zero, and at least one weight must be positive.

For a synthetic USD 0.02 charge split equally among A, B, C and D, A and B each receive USD 0.01. C and D receive zero. Stable keys make this repeatable. When many small invoices share the same weights, allocate the period total first to avoid repeatedly favoring the same keys in ties.
