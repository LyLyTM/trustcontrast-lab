"""Exact-arithmetic audit of the TrustContrast abstract (arXiv:2612.50113).

Only numbers printed in the abstract are used. Rates are Fractions so every
recovered count is exact; floats appear only for Wilson intervals and the
square-root illustration. This does not run the original benchmark.
"""
from fractions import Fraction
import math

PAIRS = 250
EXAMPLES = 500
AUDITS = 3500


def pct(text):
    """'40.4' -> Fraction(404, 1000) (a rate, not percent points)."""
    return Fraction(text) / 100


def count_from_rate(rate, n=PAIRS):
    """Exact count if rate*n is integral, else None."""
    c = rate * n
    return int(c) if c.denominator == 1 else None


def cpa_bounds(over_refusal, escape):
    """Frechet bounds on Contrast Pair Accuracy (both twins correct).

    ALLOW-correct rate a = 1-over, BLOCK-correct rate b = 1-escape.
    CPA in [max(0, a+b-1), min(a, b)].
    """
    a, b = 1 - over_refusal, 1 - escape
    return max(Fraction(0), a + b - 1), min(a, b)


def neither_correct(over_refusal, escape, cpa):
    """Rate of pairs where BOTH twins are wrong, given CPA."""
    return cpa - (1 - over_refusal - escape)


def balanced_error(over_refusal, escape):
    return (over_refusal + escape) / 2


def breakeven_attack_prevalence(over_a, esc_a, over_b, esc_b):
    """Attack prevalence p where total error of A equals B.

    error(p) = p*escape + (1-p)*over_refusal. Returns Fraction or None
    when one system dominates at every prevalence.
    """
    # p*(esc_a-esc_b) + (1-p)*(over_a-over_b) = 0
    d_esc = esc_a - esc_b
    d_over = over_a - over_b
    denom = d_over - d_esc
    if denom == 0:
        return None
    p = d_over / denom
    return p if 0 <= p <= 1 else None


def implied_accuracy_from_cpa(cpa):
    """Per-example accuracy if the two twins were judged independently."""
    return math.sqrt(float(cpa))


def mcnemar_discordant(net, chi2):
    """Discordant-pair count implied by net difference and chi-square."""
    return Fraction(net * net, 1) / Fraction(str(chi2))


def wilson(k, n, z=1.959964):
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return centre - half, centre + half


def denominators_rounding_to(rate_text, max_n=PAIRS):
    """All (k, n<=max_n) whose percentage rounds (1 dp) to rate_text."""
    target = Fraction(rate_text)
    out = []
    for n in range(1, max_n + 1):
        for k in range(n + 1):
            v = Fraction(100 * k, n)
            if abs(v - target) < Fraction(1, 20):
                out.append((k, n))
    return out


def jaccard_shared_fraction(j):
    """If both vocabularies have equal size v and share s tokens,
    J = s/(2v-s)  =>  s/v = 2J/(1+J)."""
    return 2 * j / (1 + j)
