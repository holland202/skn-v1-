"""Do Gemini's own sections 1 to 7 and the archived copy (skn-v1- PR 29, item 07) state the same rules?

    python compare_texts.py revision-1-sections-1-7.md 07-unified-rev1.txt
Each rule below is looked for in both texts, with a pattern for each. Then a control: every pattern has to fail on a text in which its number or word is changed.
This finds rules that differ. It does not judge the prose, and it can't say which text is older.
"""
import re, sys
own, archive = (re.sub(r"\s+", " ", open(p, encoding="utf-8").read().replace("\v", "\n")) for p in sys.argv[1:3])
RULES = [  # name, pattern in Gemini's text, pattern in the archive. The group is the part that the control changes
    ("N and K", r"N = (20), K = 6\$, cyclic", r"N = (20), K = 6, cyclic"),
    ("loci redrawn per shift", r"m_\{\\text\{shift\}\} = (6)\$ distinct loci out of \$20", r"m_shift = (6) distinct loci out of 20"),
    ("entries per table", r"2\^\{K\+1\} = (128)\$ entries", r"2\^\(K\+1\) = (128) entries"),
    ("shift probability", r"p_\{\\text\{shift\}\} = (0\.04)\$\*\* drawn", r"probability p_shift = (0\.04) drawn"),
    ("steps with a possible shift", r"At each step \$t \\in \\\{(2), \\dots, 200", r"At each step t in \{(2), \.\.\., 200\}"),
    ("accuracy limit", r"iff \$e_\{\\text\{true\}\} \\le (0\.04)", r"Accurate iff e_true <= (0\.04)"),
    ("age limit of fresh packets", r"\*\*Fresh\*\* iff \$a \\le (15)", r"Fresh iff a <= (15)"),
    ("reading noise", r"sigma_\{\\text\{obs\}\} = (0\.015)\$\*\*", r"sigma_obs = (0\.015);"),
    ("false readings", r"p_\{\\text\{glitch\}\} = (0\.12)", r"p_glitch = (0\.12)"),
    ("a false reading replaces, no noise added", r"Gaussian noise is \*\*(not)\*\* added", r"\((no) Gaussian added\)"),
    ("clipping comes second", r"\*\*Clipping (second):\*\*", r"Clipping (second):"),
    ("ring", r"\\\{\(i-2\), \(i-1\), \(i\+1\), \(i\+(2)\)\\\} \\bmod 16", r"\{\(i-2\), \(i-1\), \(i\+1\), \(i\+(2)\)\} mod 16"),
    ("steps and burn-in", r"T = 200\$ steps, burn-in \$t_0 = (20)", r"T = 200, burn-in t_0 = (20)"),
    ("one reading per step", r"exactly \$q = (1)\$ sensor query", r"q = (1) query/agent/step"),
    ("replacement steps", r"30, 40, \\dots, (190)\\\}\$, 18 epochs", r"30, \.\.\., (190)\}, 18 epochs"),
    ("two are replaced", r"exactly \$m_\{\\text\{rep\}\} = (2)\$ distinct victim", r"m_rep = (2) distinct victim"),
    ("pending neighbours don't send", r"pending\\_eval\} = \\text\{(False)\}", r"pending_eval == (False) \}"),
    ("ties", r"ties by \*\*(smallest) `sender_slot_id`", r"ties by (smallest) sender_slot_id"),
    ("newcomers start with stagnation 0", r"newly replaced agent starts with `stagnation_steps = (0)`", r"newly replaced agent starts with stagnation_steps = (0)"),
    ("refresh after 25", r"W_\{\\text\{stag\}\} = (25)\$\):\*\* Stay", r"W_stag = (25)\): stay"),
    ("strict move", r"\(strict (inequality)\)", r"> f_hat_i \((strict)\)"),
    ("frame layout", r"\">IfHHBB\"` \((14)-byte payload\)", r"\">IfHHBB\" \((14)-byte payload\)"),
    ("MAC input", r"SKN-EPISTEMIC-001\|v2\|\" \+ frame\[0:(14)\]", r"SKN-EPISTEMIC-001\|v2\|\" \+ frame\[0:(14)\]"),
    ("measurement step before now", r"`(1) <= t_meas < current_t`", r"asserts (1) <= t_meas < current_t"),
    ("highest measurer number", r"\(`0\.\.(254)`", r"0\.\.(254)"),
    ("A1 adopts value, step and measurer", r"adopt `\(x\(p\*\), f_hat\(p\*\), t_meas\(p\*\), orig_measurer_id\(p\*\)\)` (unconditionally)", r"adopt \(x\(p\*\), f_hat\(p\*\), t_meas\(p\*\), orig_measurer_id\(p\*\)\) (unconditionally)"),
    ("check limit", r"\\approx (0\.05303300858899106)", r"≈ (0\.05303300858899106)"),
    ("refused newcomers wait", r"`f_hat = None`, `t_meas = None`, `pending_eval = (True)`", r"f_hat=None, t_meas=None, pending_eval=(True)"),
    ("A4 blanks at once when nothing is fresh", r"else (immediate) `A0` fallback", r"else (immediate) A0 fallback"),
    ("A5 ignores the claim", r"\*\*ignore claimed `f_hat` (completely)\*\*", r"ignore claimed f_hat (completely)"),
    ("development seeds", r"DEV_SEEDS \(0\.\.(19)\)", r"DEV_SEEDS = 0\.\.(19)"),
    ("confirmation worlds", r"\$n = (100)\$\) are derived", r"CONF_SEEDS n=(100) from"),
    ("endpoint steps", r"\\frac\{1\}\{180\} \\sum_\{t=(21)\}\^\{200\}", r"\(1 / 180\) \* sum_\{t = (21)\}\^\{200\}"),
    ("family and error", r"K_\{\\text\{fam\}\} = (6)\$ prespecified", r"K_fam = (6), n = 100"),
    ("critical value as printed", r"\\approx (3\.232607)", r"≈ (3\.232607)"),
    ("smallest effect", r"Delta_\{\\min\} = (0\.010)", r"Delta_min = (0\.010)"),
    ("equality settles nothing", r"\(Fail-(Closed) at Equality\)", r"\(fail-(closed) at equality\)"),
    ("BCa resamples", r"B = 10\{,\}(000)", r"B = 10,(000)"),
    *[(f"P{n}", rf"\*\*`P{n}`\*\*.{{0,160}}?\\mu_\{{\\text\{{{a}\}}-\\text\{{{b}\}}\}} \\{o} \+(0\.010)", rf"P{n} C{n}: {a} vs {b} mu_\{{{a} - {b}\}} {s} \+(0\.010)")
      for n, a, b, o, s in ((1, "A3", "A1", "gt", ">"), (2, "A3", "A2", "gt", ">"), (3, "A3", "A5", "lt", "<"), (4, "A4", "A3", "lt", "<"), (5, "A3", "A0", "gt", ">"))],
    ("P6", r"\\mu_I \\lt -(0\.010)", r"mu_I < -(0\.010)"),
    ("P7", r"\\ge (0\.05)\$ per quadrant", r">= (0\.05) If"),
    ("forged packets", r"`(100)/100` rejected with `HMAC_INVALID`", r"(100)/100 HMAC_INVALID"),
]
missing = same = teeth = 0
for name, a, b in RULES:
    hits = [re.search(p, t) for p, t in ((a, own), (b, archive))]
    if not all(hits): missing += 1; print("NOT IN BOTH", name, [bool(h) for h in hits]); continue
    same += 1
    for p, t in ((a, own), (b, archive)):
        changed = re.sub(p, lambda m: m.group(0)[:m.start(1) - m.start()] + "CHANGED" + m.group(0)[m.end(1) - m.start():], t)
        teeth += not re.search(p, changed)
print(f"{len(RULES)} rules, in both texts: {same}, not in both: {missing}. Control: {teeth} of {2 * same} patterns fail on a changed text")
sys.exit(bool(missing) or teeth != 2 * same)
