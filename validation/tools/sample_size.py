#!/usr/bin/env python3
"""How many messages does a claim need? Wilson 95% interval half-width for a rate p measured on n messages.
    python3 validation/tools/sample_size.py [--test-fraction 0.30] [--deff 1.0]
The n in the first table is needed IN THE SEALED TEST. split.py gives the test only --test-fraction of the campaigns, so the second table
shows how many messages must be COLLECTED. --deff is a design effect for campaign clustering (effective n = n / deff)."""
import argparse, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
def need(p, hw):
    n = 10
    while True:
        lo, hi = C.wilson(round(p * n), n)
        if (hi - lo) / 2 <= hw: return n
        n += 1

def exact_binomial_n(p0, p1, alpha=0.05, power=0.80, direction='lower', cap=20000):
    """Smallest iid Bernoulli n reaching power for a one-sided exact binomial test."""
    from scipy.stats import binom
    for n in range(10, cap + 1):
        if direction == 'lower':
            # Largest k with P_p0(X <= k) <= alpha.
            k = int(binom.ppf(alpha, n, p0))
            while k >= 0 and binom.cdf(k, n, p0) > alpha: k -= 1
            while k < n and binom.cdf(k + 1, n, p0) <= alpha: k += 1
            achieved = binom.cdf(k, n, p1) if k >= 0 else 0.0
        else:
            # Smallest k with P_p0(X >= k) <= alpha.
            k = int(binom.ppf(1 - alpha, n, p0)) + 1
            while k <= n and binom.sf(k - 1, n, p0) > alpha: k += 1
            while k > 0 and binom.sf(k - 2, n, p0) <= alpha: k -= 1
            achieved = binom.sf(k - 1, n, p1) if k <= n else 0.0
        if achieved >= power: return n, achieved
    return None, 0.0
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--test-fraction', type=float, default=C.TEST_FRACTION)
    ap.add_argument('--deff', type=float, default=1.0)
    ap.add_argument('--alpha', type=float, default=0.05)
    ap.add_argument('--power', type=float, default=0.80)
    ap.add_argument('--h1-alt', type=float, default=0.80)
    ap.add_argument('--h2-alt', type=float, default=0.03)
    a = ap.parse_args()
    if not 0 < a.test_fraction <= 1 or a.deff < 1 or not 0 < a.alpha < 1 or not 0 < a.power < 1:
        ap.error('test fraction, alpha and power must be in (0,1); design effect must be >=1')
    print('Messages needed in the class for a 95% Wilson interval of at most +-hw around the observed rate\n')
    print('observed rate                 +-0.10   +-0.07   +-0.05   +-0.03   +-0.01')
    for label, p in [('recall 0.90 (needs SCAMS)', 0.90), ('recall 0.80 (needs SCAMS)', 0.80), ('false-alarm rate 0.05 (HONEST)', 0.05), ('false-alarm rate 0.01 (HONEST)', 0.01)]:
        print(f'{label:<30}' + ''.join(f'{need(p, hw):>8}' for hw in (0.10, 0.07, 0.05, 0.03, 0.01)))
    print('\nThese are per CLASS and per language: a claim about Nepali recall needs that many Nepali scams, a claim about the false-alarm rate that many honest Nepali messages.')
    print('Campaign-level correlation makes the real requirement larger; collect many campaigns, not many copies of one.')
    print(f'\nHow many to COLLECT per language and class so that the sealed test (about {a.test_fraction:.0%} of campaigns, design effect {a.deff:g}) reaches the +-0.05 precision floors:')
    for label, p in [('scams (recall about 0.90)', 0.90), ('honest (false-alarm rate about 0.05)', 0.05)]:
        n = need(p, 0.05)
        print(f'  {label:<40} test needs {math.ceil(n * a.deff)}; collect about {math.ceil(n * a.deff / a.test_fraction)}')
    test_200 = round(200 * a.test_fraction)
    lo, hi = C.wilson(round(0.9 * test_200), test_200)
    zero_hi = C.wilson(0, test_200)[1]
    print(f'What a collection of 200 per class and language gives: about {test_200} in the test; recall +-{(hi-lo)/2:.2f} (if recall is 0.90); with 0 false alarms the 95% upper bound on the false-alarm rate is {zero_hi:.3f}.')
    print('Anything below the floor is reported as descriptive only. The preregistration states the floors for the TEST partition.')
    print('\nConfirmatory-hypothesis power checks (exact one-sided binomial; iid approximation):')
    for name, p0, p1, direction in [('H1 recall < 0.90', 0.90, a.h1_alt, 'lower'), ('H2 FPR > 0.01', 0.01, a.h2_alt, 'upper')]:
        n, achieved = exact_binomial_n(p0, p1, a.alpha, a.power, direction)
        if n is None:
            print(f'  {name}: no solution found')
        else:
            collect = math.ceil(n * a.deff / a.test_fraction)
            print(f'  {name}: n={n} effective test messages (power={achieved:.2f}); approximate collection for the pooled test target: {collect}')
    print('These power values assume independent messages; campaign clustering reduces effective n. Use --deff as a planning approximation and report campaign-cluster bootstrap intervals. The 141-scam / 82-honest per-language floors are precision floors, not guarantees of confirmatory power for H1/H2.')

if __name__ == '__main__':
    main()
