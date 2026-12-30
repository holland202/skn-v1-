// Hand-set worlds with answers that follow from the rules alone. No seed of any study is scored here.
#define SEARCH7_AS_LIBRARY
#include "search7.cpp"
int failures = 0, checks = 0;
void check(bool ok, const string& what) { ++checks; if (!ok) { ++failures; std::cout << "FAILED  " << what << "\n"; } }
const Arm& arm(const string& name) { for (auto& a : ARMS) if (name == a.name) return a; std::cerr << "no arm " << name << "\n"; std::exit(3); }
World flat(long seed, double chance) {  // the seed only supplies draws and starts; terrain and chances are set by hand
    World w(seed, Single);
    for (auto& zone : w.rate) for (auto& phase : zone) phase.fill(chance);
    return w;
}
int main() {
    const long S = 72600000;  // development seed
    for (auto& a : ARMS) {
        string n = a.name;
        World sure = flat(S, 1), never = flat(S, 0);
        Row r = play(sure, 0, a); check(r.finds == r.unique && std::abs(r.expected - r.unique) < 1e-9, n + ": with chance 1 every first visit is a find");
        Row z = play(never, 0, a); check(z.finds == 0 && z.expected == 0, n + ": with chance 0 nothing is found");
        check(r.sent + r.heard == WALKERS * r.unique && r.lost == 0, n + ": with no loss everybody ends up knowing every visited cell");
        Row dark = play(sure, 100, a); check(dark.heard == 0 && dark.lost == dark.sent, n + ": with total loss nothing arrives");
        check(dark.learned == (a.layout == Blind ? 0 : dark.sent), n + ": with total loss everybody but the blind arm still learns from its own finds");
        check(r.learned == (a.layout == Blind ? 0 : a.shared ? r.sent + r.heard : r.sent), n + ": own arms learn only from their own outcomes, the blind arm from none");
        check(r.numbers <= 528, n + ": at most 528 stored numbers");
        World real(S, Hidden); Row one = play(real, 30, a), two = play(real, 30, a); check(one.path == two.path, n + ": a second mission starts from an empty memory");
    }
    for (auto pair : {std::pair<const char*, const char*>{"own-plain", "all-one"}, {"own-fixed", "all-fixed"}, {"own-learned", "all-learned"}}) for (int b = 0; b < 4; b++) {
        World w(S, Borders(b)); check(play(w, 100, arm(pair.first)).path == play(w, 100, arm(pair.second)).path, string(pair.first) + ": without messages own and shared are the same searcher");
        check(play(w, 0, arm(pair.first)).path != play(w, 0, arm(pair.second)).path, string(pair.first) + ": with messages they are not");
    }
    for (int b = 1; b < 4; b++) {  // finds differ between the borders, positions do not
        World h(S, Hidden), w(S, Borders(b)); Row x = play(h, 30, arm("blind")), y = play(w, 30, arm("blind"));
        check(x.walk == y.walk && x.path != y.path, string("blind walks the same way under hidden and ") + BORDERS[b]);
        check(play(h, 30, arm("own-near")).walk != play(w, 30, arm("own-near")).walk, string("a searcher that remembers does not, under ") + BORDERS[b]);
    }
    {   // walk by hand: positions alone, in searcher order
        World w = flat(S, 1), v = flat(S, 0); check(play(w, 100, arm("blind")).walk == play(v, 100, arm("blind")).walk, "walk does not see finds");
        check(play(w, 100, arm("blind")).path != play(v, 100, arm("blind")).path, "path does");
    }
    for (auto pair : {std::pair<const char*, const char*>{"own-near-16-2", "all-near"}, {"own-near", "all-near-8-3"}, {"own-told-16", "all-told"}}) {
        const Arm x = arm(pair.first), y = arm(pair.second); check(x.layout == y.layout && x.strength == y.strength && x.reach == y.reach && !x.shared && y.shared, string(pair.first) + " and " + pair.second + " differ only in hearing outcomes");
        World w(S, Hidden); check(play(w, 100, x).path == play(w, 100, y).path, string(pair.first) + ": without messages the same searcher as " + pair.second); check(play(w, 30, x).path != play(w, 30, y).path, string(pair.first) + ": with messages it is not");
    }
    { World w(S, Single); check(play(w, 0, arm("all-one")).path == play(w, 0, arm("all-told")).path, "one region: told borders are no news"); }
    {   // a known border: shift 5 = 8 right, 8 down. Kind 0 always pays left of it and never right of it, and so on.
        World w = flat(S, 0); for (int z = 0; z < CELLS; z++) w.region[z] = shifted_zone(5, z);
        for (int q = 0; q < ZONES; q++) for (auto& phase : w.rate[q]) for (int k = 0; k < KINDS; k++) phase[k] = (k + q) % 4 < 2;
        Memory m(arm("all-learned"), w); Rng r(1); int right = 0;
        for (int t = 0; t < 400; t++) { m.fade(); for (int i = 0; i < 4; i++) { int z = r.pick(CELLS); if (w.kind[z] >= 0) m.learn(z, w.chance(z, 0) > .5, 1); } right += t >= 200 && m.best == 5; }
        check(right == 200, "learned borders: finds the one layout that explains every report (" + std::to_string(right) + " of 200 ticks)");
        int good = 0, all = 0; for (int z = 0; z < CELLS; z++) if (w.kind[z] >= 0) { all++; good += (m.value(z) > .25) == (w.chance(z, 0) > .5); }
        check(good == all, "learned borders: every cell that pays is rated above a quarter, every other below");
    }
    {   // nearness: one report counts exp(-distance / reach), by hand for the block itself, one block away and across the wrapped edge
        World w = flat(S, 0); w.kind.fill(0); Memory m(arm("all-near"), w); m.learn(0, 1, .5);
        auto want = [](double d) { double g = .5 * std::exp(-d / 2); return (g + 4) / (g + 16); };
        check(std::abs(m.value(7 * SIDE + 7) - want(0)) < 1e-8, "nearness: same block"); check(std::abs(m.value(8) - want(1)) < 1e-8, "nearness: next block");
        check(std::abs(m.value(63) - want(1)) < 1e-8, "nearness: next block across the edge"); check(std::abs(m.value(32 * SIDE + 32) - want(4 * std::sqrt(2.))) < 1e-8, "nearness: farthest block");
        m.fade(); double g = .5 * .94; check(std::abs(m.value(0) - (g + 4) / (g + 16)) < 1e-8, "fading: one tick takes 6 per cent");
    }
    {   // own finds count although the report was lost; a teammate's report about a known cell is ignored
        World w = flat(S, 1); Row a = play(w, 100, arm("all-one")); check(a.learned >= a.unique && a.learned > 0, "a lost report is not a lost memory");
    }
    {   // bursts: about 30 per cent of the time, in stretches of about 8 ticks
        double out = 0, runs = 0; for (long s = 72500000; s < 72500100; s++) { World w(s, Hidden); for (int i = 0; i < WALKERS; i++) for (int t = 0; t < TICKS; t++) { out += w.outage[t][i]; runs += w.outage[t][i] && (t == 0 || !w.outage[t - 1][i]); } }
        double share = out / (100. * WALKERS * TICKS), length = out / runs; check(share > .27 && share < .33, "bursts: share " + std::to_string(share)); check(length > 7 && length < 9, "bursts: length " + std::to_string(length));
    }
    {   // borders: hidden and guess hold the same pattern, moved; blobs use four regions; single uses one
        int moved = 0, four = 0; for (long s = 72500000; s < 72500050; s++) { World h(s, Hidden), g(s, Guess), o(s, Single), b(s, Blobs); array<int, 4> nh{}, ng{}, nb{}; int no = 0;
            for (int z = 0; z < CELLS; z++) { nh[h.region[z]]++; ng[g.region[z]]++; nb[b.region[z]]++; no += o.region[z]; } moved += h.region != g.region; four += nb[0] && nb[1] && nb[2] && nb[3];
            check(nh == ng && no == 0 && h.kind == g.kind && h.lottery == b.lottery, "borders: only the borders differ, seed " + std::to_string(s)); }
        check(moved >= 49 && four >= 49, "borders: moved " + std::to_string(moved) + ", four blobs " + std::to_string(four));
    }
    std::cout << checks - failures << " of " << checks << " hand checks passed\n"; return failures != 0;
}
