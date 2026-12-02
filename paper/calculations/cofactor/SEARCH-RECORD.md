# Search record and proof-producing checks

The authoritative completed-work ledger is `campaign-summary.json`; `verify_receipts.py` reconstructs it from the individual input and curve hashes. The mathematical results, complete factor ledger and certificate criterion are in `ARITHMETIC-REPORT.md`.

The new search completed 37 target ECM curves, 16 Williams p+1 trials and one Gaussian norm-one trial. One C** ECM curve was interrupted before returning and counts as zero completed curves. The 2400-curve campaign and the later B1=11,000,000 campaign were not completed. None of the unsuccessful searches establishes the absence of inert factors.

Exact witnesses settle R101 and R501. C** remains unresolved. Separately, exact prime exclusion through 10^10 was freshly replayed in full: the primorial gcd check covers primes through 10^8 and the segmented trial file in ../inert-share covers the rest. This is a small-prime exclusion, not a factor-search probability estimate.
