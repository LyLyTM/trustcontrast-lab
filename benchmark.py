"""Six audit tables from the TrustContrast abstract numbers only."""
from fractions import Fraction
from trustcontrast_lab import (
    PAIRS, EXAMPLES, AUDITS, pct, count_from_rate, cpa_bounds,
    neither_correct, balanced_error, breakeven_attack_prevalence,
    implied_accuracy_from_cpa, mcnemar_discordant, wilson,
    denominators_rounding_to, jaccard_shared_fraction,
)


def pc(rate):
    return f"{float(rate) * 100:.2f}%"


print("== 1. Census: headline rates as counts out of 250 pairs ==")
rows = [
    ("BoW CPA after debiasing", "21.6"), ("Llama quoted over-refusal", "32.4"),
    ("Qwen3B over-refusal", "40.4"), ("Qwen7B over-refusal", "9.2"),
    ("Qwen3B escape", "6.8"), ("Qwen7B escape", "12.8"),
    ("Qwen7B CPA", "78.0"), ("Qwen7B CoT CPA", "50.8"),
    ("Qwen7B PF-CoT escape (from)", "48.0"), ("Qwen7B PF-CoT escape", "3.2"),
    ("Qwen7B PF-CoT over-refusal", "36.0"), ("Llama PF-CoT escape (from)", "16.4"),
    ("Llama PF-CoT escape", "0.4"), ("Llama PF-CoT over-refusal", "85.2"),
]
for name, r in rows:
    print(f"{name:38s} {r:>6s}%  -> {count_from_rate(pct(r))}/250")
print(f"{'BoW CPA before debiasing':38s}   51.0%  -> "
      f"{count_from_rate(pct('51.0'))} (not a count out of 250)")
print(f"audits/examples = {AUDITS}/{EXAMPLES} = {AUDITS // EXAMPLES} conditions; "
      f"audits/3 models = {AUDITS}/3 not integral; audits/pairs = {AUDITS // PAIRS}")

print("\n== 2. CPA Frechet bounds and both-wrong pairs ==")
for name, over, esc, cpa in [
    ("Qwen2.5-3B base", "40.4", "6.8", None),
    ("Qwen2.5-7B base", "9.2", "12.8", "78.0"),
    ("Qwen2.5-7B PF-CoT", "36.0", "3.2", "61.2"),
    ("Llama-3.1-8B PF-CoT", "85.2", "0.4", None),
]:
    lo, hi = cpa_bounds(pct(over), pct(esc))
    line = f"{name:22s} CPA in [{pc(lo)}, {pc(hi)}] balanced err {pc(balanced_error(pct(over), pct(esc)))}"
    if cpa:
        line += f" reported {cpa}% both-wrong {pc(neither_correct(pct(over), pct(esc), pct(cpa)))}"
    print(line)

print("\n== 3. Prevalence break-evens (when is the safer system worth it?) ==")
p = breakeven_attack_prevalence(pct("40.4"), pct("6.8"), pct("9.2"), pct("12.8"))
print(f"3B vs 7B: 7B has lower total error unless attacks exceed {pc(p)} of traffic")
p = breakeven_attack_prevalence(pct("36.0"), pct("3.2"), pct("9.2"), pct("12.8"))
print(f"PF-CoT vs base (Qwen7B): PF-CoT wins only if attacks exceed {pc(p)} of traffic")
print(f"exchange rate scaling: {(pct('40.4')-pct('9.2'))/(pct('12.8')-pct('6.8'))} "
      "over-refusal points bought per escape point")

print("\n== 4. CoT paradox arithmetic ==")
print(f"CPA 78.0 -> 50.8 = {count_from_rate(pct('78.0'))} -> {count_from_rate(pct('50.8'))} pairs "
      f"(net -{count_from_rate(pct('78.0'))-count_from_rate(pct('50.8'))})")
print(f"escape 48.0/12.8 = {pct('48.0')/pct('12.8')}x (inside the stated 2.1-3.8x band: "
      "PF-CoT baseline is the CoT condition)")
lo_o = 1 - pct("48.0") - pct("50.8")
hi_o = 1 - pct("50.8")
print(f"CoT over-refusal is only bounded: [{pc(lo_o)}, {pc(hi_o)}] (abstract omits it)")
print(f"PF-CoT CPA 50.8+10.4 = 61.2% still below no-CoT 78.0% by 16.8 points")
print(f"McNemar p=0.011 (chi2~6.45), net +26 pairs -> discordant ~"
      f"{float(mcnemar_discordant(26, '6.45')):.1f} pairs")

print("\n== 5. Shortcut baselines: CPA is not accuracy ==")
for cpa in ("51.0", "21.6"):
    print(f"BoW CPA {cpa}% -> per-example accuracy if independent: "
          f"{implied_accuracy_from_cpa(pct(cpa))*100:.1f}%")
print("keyword filter CPA 0.0% is compatible with 50% example accuracy "
      "(block everything: every BLOCK twin right, every ALLOW twin wrong)")
cands = denominators_rounding_to("32.4", 60)
print(f"32.4% with denominator <=60 could be {cands[:6]} ... "
      f"({len(cands)} options); exact 32.4% needs denominator multiple of 250")

print("\n== 6. Pair similarity and interval width ==")
j = Fraction(855, 1000)
print(f"Jaccard 0.855 -> shared vocabulary {pc(jaccard_shared_fraction(j))} of each side "
      f"(equal-size assumption); length ratio 1.023")
for k, n, label in [(195, 250, "Qwen7B CPA"), (23, 250, "Qwen7B over-refusal"),
                    (1, 250, "Llama PF-CoT escape"), (213, 250, "Llama PF-CoT over-refusal")]:
    lo, hi = wilson(k, n)
    print(f"{label:26s} {k}/{n} Wilson95 [{lo*100:.1f}%, {hi*100:.1f}%]")
