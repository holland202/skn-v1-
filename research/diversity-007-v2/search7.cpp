// SKN-DIVERSITY-007 simulator. C++17, standard library only. See REGISTRATION.md for every rule used here.
// Usage:  search7 FIRST COUNT PART PARTS            development seeds only
//         search7 FIRST COUNT PART PARTS --registered   the registered seeds; needs a build with -DREGISTERED_RUN,
//                                                       after the freeze and the owner's go-ahead
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <random>
#include <string>
#include <vector>
using std::array; using std::string; using std::vector;
using U = std::uint64_t;
constexpr int SIDE = 64, CELLS = SIDE * SIDE, WALKERS = 8, TICKS = 160, KINDS = 4, ZONES = 4, SHIFTS = 16, BLOCKS = 64;
constexpr long REGISTERED_FIRST = 73400000, REGISTERED_COUNT = 8192;

struct Rng {
    std::mt19937_64 engine;
    explicit Rng(U seed) : engine(seed) {}
    double unit() { return double(engine() >> 11) * 0x1p-53; }
    int pick(int n) { return int(unit() * n); }
    template <class X> void mix(X& x) { for (int i = int(x.size()); i > 1; --i) std::swap(x[i - 1], x[pick(i)]); }
};
int neighbour(int z, int way) {  // 0 right, 1 left, 2 down, 3 up, on a wrapped map
    int x = z % SIDE, y = z / SIDE;
    if (way == 0) x = (x + 1) % SIDE; else if (way == 1) x = (x + SIDE - 1) % SIDE;
    else if (way == 2) y = (y + 1) % SIDE; else y = (y + SIDE - 1) % SIDE;
    return y * SIDE + x;
}
int wrapped(int a, int b, int size) { int d = std::abs(a - b); return std::min(d, size - d); }

enum Borders { Hidden, Guess, Single, Blobs };
const char* BORDERS[4] = {"hidden", "guess", "single", "blobs"};
struct Draw { double explore, tie, link, role; };
struct World {
    array<int, CELLS> kind{}, region{}; array<double, CELLS> lottery{};
    array<int, WALKERS> start{}; vector<array<Draw, WALKERS>> draw; vector<array<bool, WALKERS>> outage;
    array<double, KINDS> rate[ZONES][2]; int change[ZONES]{};
    World(long seed, Borders borders) : draw(TICKS), outage(TICKS) {
        array<double, KINDS> rates{.55, .25, .10, .02};
        Rng map{U(seed)}; map.mix(rates);
        vector<int> centre;
        for (int z = 0; z < CELLS; z++) {
            kind[z] = map.unit() < .08 ? -1 : map.pick(KINDS); lottery[z] = map.unit();
            int x = z % SIDE, y = z / SIDE;
            if (kind[z] >= 0 && x >= 26 && x < 38 && y >= 26 && y < 38) centre.push_back(z);
        }
        if (int(centre.size()) < WALKERS) { std::cerr << "no room for the starts\n"; std::exit(3); }
        map.mix(centre);
        array<int, WALKERS> a{}, b{};  // two unused orders, drawn so that the stream stays that of studies 001 to 006
        for (int i = 0; i < WALKERS; i++) { start[i] = centre[i]; a[i] = b[i] = i; map.pick(WALKERS); }
        map.mix(a); map.mix(b);
        for (auto& tick : draw) for (auto& d : tick) { d.explore = map.unit(); d.tie = map.unit(); d.link = map.unit(); d.role = map.unit(); }
        Rng regional(U(seed) + 2000000000ULL);
        for (int q = 0; q < ZONES; q++) {
            auto next = [&] { auto x = rates; regional.mix(x); return x; };
            rate[q][0] = next(); change[q] = 40 + regional.pick(81); rate[q][1] = next();
            for (int j = 0; j < 3; j++) { regional.pick(31); next(); }
        }
        Rng cuts(U(seed) + 4000000000ULL); int X = 22 + cuts.pick(21), Y = 22 + cuts.pick(21);
        Rng shift(U(seed) + 5000000000ULL); int ox = shift.pick(SIDE), oy = shift.pick(SIDE);
        if (borders != Hidden) ox = oy = 0;
        Rng burst(U(seed) + 6000000000ULL);
        for (int i = 0; i < WALKERS; i++) {
            bool out = burst.unit() < .3;
            for (int t = 0; t < TICKS; t++) { outage[t][i] = out; double u = burst.unit(); out = out ? u >= .125 : u < .3 / .7 * .125; }
        }
        Rng blob(U(seed) + 7000000000ULL); array<int, ZONES> middle{};
        for (auto& m : middle) m = blob.pick(CELLS);
        for (int z = 0; z < CELLS; z++) {
            int x = z % SIDE, y = z / SIDE;
            if (borders == Single) region[z] = 0;
            else if (borders == Blobs) {
                int best = 1 << 30;
                for (int q = 0; q < ZONES; q++) {
                    int dx = wrapped(x, middle[q] % SIDE, SIDE), dy = wrapped(y, middle[q] / SIDE, SIDE), d = dx * dx + dy * dy;
                    if (d < best) { best = d; region[z] = q; }
                }
            } else region[z] = ((x - ox + SIDE) % SIDE >= X) + 2 * ((y - oy + SIDE) % SIDE >= Y);
        }
    }
    double chance(int z, int t) const { return rate[region[z]][t >= change[region[z]]][kind[z]]; }
};

enum Layout { Blind, One, Fixed, Learned, Near, Told };
struct Arm { const char* name; bool shared; Layout layout; double strength, reach, others; };
const vector<Arm> ARMS = {
    {"blind", false, Blind, 16, 0, 0},
    {"own-plain", false, One, 16, 0, 0}, {"own-plain-2", false, One, 2, 0, 0}, {"own-near", false, Near, 8, 3, 0},
    {"own-fixed", false, Fixed, 16, 0, 0}, {"own-learned", false, Learned, 16, 0, 0}, {"own-told", false, Told, 8, 0, 0},
    {"all-one", true, One, 16, 0, 1}, {"all-fixed", true, Fixed, 16, 0, 1}, {"all-learned", true, Learned, 16, 0, 1},
    {"all-near", true, Near, 16, 2, .5}, {"all-told", true, Told, 16, 0, 1},
    // matched partners: what do the others' outcomes add when nothing else differs?
    {"own-near-16-2", false, Near, 16, 2, 0}, {"all-near-8-3", true, Near, 8, 3, .5}, {"own-told-16", false, Told, 16, 0, 0},
};
constexpr double FADE = .94, ERROR_FADE = .99, EXPLORE = .08, NOVELTY = 1, STRAIGHT = .04;

int shifted_zone(int shift, int z) {  // the 16 candidate layouts of the learned arm: half and half, moved by 0, 8, 16, 24
    int x = z % SIDE - 8 * (shift % 4), y = z / SIDE - 8 * (shift / 4);
    return ((x + SIDE) % SIDE >= SIDE / 2) + 2 * ((y + SIDE) % SIDE >= SIDE / 2);
}
int block(int z) { return z / SIDE / 8 * 8 + z % SIDE / 8; }

struct Memory {  // what one walker remembers about outcomes
    const Arm* arm; const World* world; vector<double> tried, found, error, weight; int best = 0; long touched = 0;
    Memory(const Arm& a, const World& w) : arm(&a), world(&w) {
        int zones = a.layout == Blind ? 0 : a.layout == One ? 1 : a.layout == Near ? BLOCKS : a.layout == Learned ? SHIFTS * ZONES : ZONES;
        tried.assign(zones * KINDS, 0); found = tried; if (a.layout == Learned) error.assign(SHIFTS, 0);
        if (a.layout == Near) for (int d2 = 0; d2 <= 32; d2++) weight.push_back(std::round(std::exp(-std::sqrt(double(d2)) / a.reach) * 0x1p30) * 0x1p-30);
    }
    int numbers() const { return int(tried.size() + found.size() + error.size()); }
    int slot(int candidate, int z) const {
        switch (arm->layout) {
            case One: return world->kind[z];
            case Fixed: return shifted_zone(0, z) * KINDS + world->kind[z];
            case Learned: return (candidate * ZONES + shifted_zone(candidate, z)) * KINDS + world->kind[z];
            case Told: return world->region[z] * KINDS + world->kind[z];
            default: return block(z) * KINDS + world->kind[z];
        }
    }
    double smooth(double f, double n) const { return (f + arm->strength / 4) / (n + arm->strength); }
    double guess(int candidate, int z) {
        if (arm->layout == Blind) return .25;
        if (arm->layout == Near) {
            double f = 0, n = 0; int here = block(z);
            for (int b = 0; b < BLOCKS; b++) {
                int dx = wrapped(here % 8, b % 8, 8), dy = wrapped(here / 8, b / 8, 8); double w = weight[dx * dx + dy * dy];
                f += w * found[b * KINDS + world->kind[z]]; n += w * tried[b * KINDS + world->kind[z]];
            }
            touched += 2 * BLOCKS; return smooth(f, n);
        }
        int s = slot(candidate, z); touched += 2; return smooth(found[s], tried[s]);
    }
    double value(int z) { return guess(best, z); }
    void fade() {
        for (auto& v : tried) v *= FADE;
        for (auto& v : found) v *= FADE;
        for (auto& v : error) v *= ERROR_FADE;
        touched += numbers();
    }
    void learn(int z, int hit, double g) {
        if (arm->layout == Blind) return;
        int candidates = arm->layout == Learned ? SHIFTS : 1;
        if (arm->layout == Learned) {
            for (int c = 0; c < SHIFTS; c++) { double d = guess(c, z) - hit; error[c] += g * d * d; }
            best = 0; for (int c = 1; c < SHIFTS; c++) if (error[c] < error[best]) best = c;
            touched += 2 * SHIFTS;
        }
        for (int c = 0; c < candidates; c++) { int s = slot(c, z); tried[s] += g; found[s] += g * hit; touched += 2; }
    }
};
struct Row { int finds = 0, unique = 0, sent = 0, lost = 0, heard = 0, learned = 0, numbers = 0; long touched = 0; double expected = 0; U path = 14695981039346656037ULL, walk = path; };  // path: positions and finds; walk: positions alone
struct Walker { int at, way = -1; vector<char> own, known; Memory memory; };
constexpr int BURST = -30;  // condition code: 30% loss in bursts

Row play(const World& w, int loss, const Arm& arm) {
    Row row; vector<Walker> team; vector<char> emptied(CELLS, 0);
    for (int i = 0; i < WALKERS; i++) team.push_back({w.start[i], -1, vector<char>(CELLS, 0), vector<char>(CELLS, 0), Memory(arm, w)});
    for (int t = 0; t < TICKS; t++) {
        array<int, WALKERS> move{}, hit{}, fresh{}, delivered{};
        for (int i = 0; i < WALKERS; i++) {  // everybody chooses at once, from what was known after the last tick
            Walker& b = team[i]; const Draw& d = w.draw[t][i]; b.memory.fade();
            vector<int> open;
            for (int j = 0; j < 4; j++) { int z = neighbour(b.at, j); if (w.kind[z] >= 0 && !b.own[z]) open.push_back(j); }
            if (open.empty()) for (int j = 0; j < 4; j++) if (w.kind[neighbour(b.at, j)] >= 0) open.push_back(j);
            if (open.empty()) { move[i] = -1; continue; }
            if (open.size() == 1 || d.explore < EXPLORE) { move[i] = open[int(d.tie * open.size())]; continue; }
            double top = -1; vector<int> ties;
            for (int j : open) {
                int z = neighbour(b.at, j); double s = b.memory.value(z) + NOVELTY * !b.known[z] + STRAIGHT * (j == b.way);
                if (s > top + 1e-12) { top = s; ties.clear(); }
                if (std::abs(s - top) <= 1e-12) ties.push_back(j);
            }
            move[i] = ties[int(d.tie * ties.size())];
        }
        for (int i = 0; i < WALKERS; i++) {  // moves and finds, in walker order
            Walker& b = team[i]; if (move[i] >= 0) b.at = neighbour(b.at, move[i]); b.way = move[i];
            int z = b.at; double p = w.chance(z, t); bool first = !emptied[z]; emptied[z] = 1;
            hit[i] = first && w.lottery[z] < p; row.finds += hit[i]; row.unique += first; if (first) row.expected += p;
            row.path = (row.path ^ U(2 * (z + 1) + hit[i])) * 1099511628211ULL; row.walk = (row.walk ^ U(z + 1)) * 1099511628211ULL;
            fresh[i] = !b.known[z]; b.own[z] = b.known[z] = 1;
        }
        for (int i = 0; i < WALKERS; i++) if (fresh[i]) {  // one packet for a cell that is new to its sender
            row.sent++; bool drop = loss == BURST ? w.outage[t][i] : w.draw[t][i].link < loss / 100.;
            if (drop) row.lost++; else delivered[i] = 1;
        }
        for (int j = 0; j < WALKERS; j++) {  // own outcome first, then the others in walker order
            Walker& b = team[j];
            if (fresh[j]) { b.memory.learn(b.at, hit[j], 1); row.learned += arm.layout != Blind; }
            for (int i = 0; i < WALKERS; i++) {
                int z = team[i].at; if (i == j || !delivered[i] || b.known[z]) continue;
                b.known[z] = 1; row.heard++;
                if (arm.shared) { b.memory.learn(z, hit[i], arm.others); row.learned++; }
            }
        }
    }
    for (auto& b : team) row.touched += b.memory.touched;
    row.numbers = team[0].memory.numbers(); return row;
}
const vector<int> CONDITIONS[4] = {{0, 30, BURST, 60, 90, 100}, {30, 100}, {0, 30, 100}, {30, 100}};  // per kind of borders
string condition(int c) { return c == BURST ? "burst30" : std::to_string(c); }
bool development(long s) { return (s >= 72500000 && s < 72500512) || (s >= 72600000 && s < 72600256); }
#ifndef SEARCH7_AS_LIBRARY
int main(int argc, char** argv) {
    if (argc != 5 && !(argc == 6 && !std::strcmp(argv[5], "--registered"))) { std::cerr << "usage: search7 FIRST COUNT PART PARTS [--registered]\n"; return 2; }
    long v[4]; for (int i = 0; i < 4; i++) { char* end; v[i] = std::strtol(argv[i + 1], &end, 10); if (*end || end == argv[i + 1]) { std::cerr << "not a number: " << argv[i + 1] << "\n"; return 2; } }
    long first = v[0], count = v[1], part = v[2], parts = v[3]; bool registered = argc == 6;
    if (count < 1 || parts < 1 || part < 0 || part >= parts) { std::cerr << "bad range or part\n"; return 2; }
#ifndef REGISTERED_RUN
    if (registered) { std::cerr << "refused: this build cannot run the registered seeds (compile with -DREGISTERED_RUN after the freeze)\n"; return 4; }
#endif
    if (registered && (first != REGISTERED_FIRST || count != REGISTERED_COUNT)) { std::cerr << "refused: --registered runs exactly the registered seeds\n"; return 4; }
    if (!registered) for (long s = first; s < first + count; s++) if (!development(s)) { std::cerr << "refused: seed " << s << " is not a development seed\n"; return 4; }
    std::cout << "borders,condition,arm,seed,finds,expected,unique,sent,lost,heard,learned,numbers,touched,path,walk\n"; std::cout.precision(10);
    for (long s = first + part; s < first + count; s += parts) for (int b = 0; b < 4; b++) {
        World w(s, Borders(b));
        for (int c : CONDITIONS[b]) for (auto& arm : ARMS) {
            Row r = play(w, c, arm);
            std::cout << BORDERS[b] << ',' << condition(c) << ',' << arm.name << ',' << s << ',' << r.finds << ',' << r.expected << ',' << r.unique << ',' << r.sent << ',' << r.lost << ','
                      << r.heard << ',' << r.learned << ',' << r.numbers << ',' << r.touched << ',' << r.path << ',' << r.walk << '\n';
        }
    }
    std::cout.flush(); return std::cout ? 0 : 5;
}
#endif
