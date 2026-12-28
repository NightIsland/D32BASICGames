// The rules of Brock again, in C++, to find a way through every level.
//
//   g++ -O2 -std=c++17 -o build/solve digger/make/solve.cpp
//   build/solve solve FILE N [beam [seed]]   look for a way through level N of FILE (a .LEV file)
//   build/solve naive FILE N                 200 games by a player who heads straight for the nearest thing he
//                                            wants and only looks two steps ahead: how many does he win?
//   build/solve trace FILE N MOVES [map]     play MOVES, and say after each step what the map adds up to
//
// Moves are a letter a step: R D L U, or . to wait, and r d l u to reach out with fire held.
// The game's own steps are in lists that it works through in order, so the same moves always give the
// same result. This program keeps to that order, and test/run.py checks that the two agree.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <queue>
#include <random>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std;
typedef unsigned char u8;
const int DC[4] = {1, 20, -1, -20};
const string CODES = ".:*OP=#D?@BW";

struct Level { string name; int need, lamp; u8 m[320]; int brock, door; vector<pair<int, int>> creatures; };
struct Mover { short c; u8 k, f; };
struct Enemy { short c; u8 type, d; };

struct State {
    u8 m[320];
    unsigned short sn[320];
    vector<Mover> now, next;
    vector<short> wake, waken, burst, burstn;
    vector<Enemy> en;
    int tk = 0, am = 0, sc = 0, need, lt, lc = 6, cb, pp = 0, de = 0;
    bool open = false, won = false;
    int kills = 0;

    void start(const Level &l) {
        memcpy(m, l.m, sizeof m);
        memset(sn, 0, sizeof sn);
        need = l.need; lt = l.lamp; cb = l.brock;
        for (auto &e : l.creatures) en.push_back({(short)e.first, (u8)e.second, 0});
        for (int c = 0; c < 300; c++) if (m[c] > 1 && m[c] < 5) waken.push_back(c);
    }
    void look(int c) { if (m[c] > 1 && m[c] < 5) waken.push_back(c); }
    void empty(int c) { look(c - 20); look(c - 21); look(c - 19); look(c - 1); look(c + 1); }

    void take(int) { am++; sc += am > need ? 20 : 10; }

    void step(char ch) {                    // lines 110 to 240 of the game
        tk++;
        now.swap(next); next.clear();
        if (de) return;
        brock(ch);
        if (won) { sc += lt * 2; return; }
        wake.swap(waken); waken.clear();
        burst.swap(burstn); burstn.clear();
        for (int c : burst) bang(c);
        for (size_t j = 0; j < now.size(); j++)
            if (now[j].f < 2 && m[now[j].c] == now[j].k + 10) rule(now[j].c, now[j].k, now[j].f);
        for (size_t j = 0; j < wake.size(); j++) {
            int c = wake[j], k = m[c];
            if (k > 1 && k < 5) { if (next.size() < 48) rule(c, k, -1); else waken.push_back(c); }
        }
        for (size_t j = tk & 1; j < en.size(); j += 2) if (en[j].c) creature(en[j]);
        if (--lc == 0) { lc = 6; if (--lt == 0) de = 2; }
        if (am >= need && !open) { open = true; for (int i = 21; i < 279; i++) if (m[i] == 7) m[i] = 8; }
    }
    void brock(char ch) {
        const char *p = strchr("RDLU", ch), *q = strchr("rdlu", ch);
        if (!ch || (!p && !q)) { pp = 0; return; }
        bool fire = !p;
        int g = fire ? q - strchr("rdlu", 'r') : p - strchr("RDLU", 'R');
        if (fire) g = string("rdlu").find(ch); else g = string("RDLU").find(ch);
        int n = cb + DC[g], k = m[n];
        if (k > 2 && k != 12) {
            if (k == 10 || k == 11) { de = 3; return; }
            if (k == 8) { won = true; return; }
            if (k > 4 || (g & 1) || fire) { pp = 0; return; }
            int i = n + DC[g];
            if (m[i] || now.size() > 48) { pp = 0; return; }
            if (++pp < 2) return;
            pp = 1;
            now.push_back({(short)i, (u8)k, 0});
            m[i] = k + 10;
        } else {
            pp = 0;
            if (k == 2 || k == 12) take(n);
            if (fire) { if (k) { m[n] = 0; empty(n); } return; }
        }
        m[cb] = 0; empty(cb);
        m[n] = 9; cb = n; sn[n] = tk;
    }
    void bang(int cc) {
        static const int ni[9] = {-21, -20, -19, -1, 0, 1, 19, 20, 21};
        for (int d : ni) {
            int n = cc + d, q = m[n];
            if (q == 9) { de = 4; continue; }
            if (q == 10 || q == 11) { squash(n); continue; }
            if (q > 12) for (auto &v : now) if (v.c == n) v.f = 2;
            if ((q == 4 || q == 14) && n != cc) burstn.push_back(n);
            if (q == 1 || q == 3 || q == 4 || q == 5 || q == 13 || q == 14) { m[n] = 0; empty(n); }
        }
    }
    void squash(int n) {
        kills++;
        for (auto &e : en) if (e.c == n) e.c = 0;
        if (m[n] == 11) { m[n] = 0; sc += 100; empty(n); }
        else { m[n] = 2; sc += 50; waken.push_back(n); }
    }
    void go(int c, int k, int n) { m[c] = 0; empty(c); m[n] = k + 10; next.push_back({(short)n, (u8)k, 1}); }
    void rule(int c, int k, int s) {
        int d = c + 20, q = m[d];
        if (q == 0) return go(c, k, d);
        if (q > 11) { if (s >= 0) next.push_back({(short)c, (u8)k, 0}); return; }
        if (q == 2 || q == 3 || q == 4) {
            if (s == 1 && q == 4) burstn.push_back(d);
            else if (!m[c - 1] && !m[c + 19]) return go(c, k, c - 1);
            else if (!m[c + 1] && !m[c + 21]) return go(c, k, c + 1);
        } else if (s == 1 && q >= 9) {
            if (q == 9) { de = 1; return go(c, k, d); }
            squash(d);
            if (m[d] == 0) return go(c, k, d);
            waken.push_back(c);
        }
        if (s < 0) return;
        m[c] = k;
        look(c - 20);
        if (s == 1 && k == 4) burstn.push_back(c);
        next.push_back({(short)c, (u8)k, 2});
    }
    bool way(int n) { return m[n] == 0 || m[n] == 9; }
    void creature(Enemy &e) {
        int c = e.c, g = e.d;
        bool go = true;
        if (e.type == 10) {
            int i = (g + 3) & 3;
            if (way(c + DC[i])) g = i;
            else if (!way(c + DC[g])) { g = (g + 1) & 3; go = false; }
        } else {
            int best = sn[c], r = -1;
            for (int i = 0; i < 4; i++) { int n = c + DC[i]; if (way(n) && sn[n] > best) best = sn[n], r = i; }
            if (r < 0) {
                best = 999;
                for (int i = 0; i < 4; i++) if (i != ((g + 2) & 3) && m[c + DC[i]] == 0) {
                    int n = c + DC[i], z = 16 * (abs(n % 20 - cb % 20) + abs(n / 20 - cb / 20));
                    if (z < best) best = z, r = i;
                }
            }
            if (r >= 0) g = r;
            else { g = (g + 2) & 3; go = m[c + DC[g]] == 0; }
        }
        e.d = g;
        if (!go) return;
        int n = c + DC[g];
        if (m[n] == 9) de = 3;
        m[c] = 0; empty(c);
        if (m[n] == 0) m[n] = e.type;
        e.c = n;
    }
    int sum() const { int s = 0; for (int c = 0; c < 300; c++) s = (s * 3 + m[c]) % 9973; return s; }
    unsigned long long key() const {
        unsigned long long h = 1469598103934665603ULL;
        for (int c = 21; c < 279; c++) h = (h ^ m[c]) * 1099511628211ULL;
        for (auto &e : en) h = (h ^ (e.c * 4 + e.d)) * 1099511628211ULL;
        for (auto &v : next) h = (h ^ (v.c * 4 + v.f)) * 1099511628211ULL;
        return (h ^ pp) * 1099511628211ULL;
    }
    // How far Brock is from the nearest thing he wants, going round boulders
    int away() const {
        static thread_local unsigned short dist[320];
        memset(dist, 255, sizeof dist);
        static thread_local int q[8000];
        int a = 0, b = 0;
        q[b++] = cb; dist[cb] = 0;
        while (a < b) {
            int c = q[a++];
            bool want = open ? m[c] == 8 : (m[c] == 2 || m[c] == 12);
            if (want) return dist[c];
            for (int g = 0; g < 4; g++) {
                int n = c + DC[g], k = m[n];
                if (dist[n] != 65535 || k == 5 || k == 6 || k == 7) continue;
                if ((k == 3 || k == 4) && ((g & 1) || m[n + DC[g]])) continue;
                dist[n] = dist[c] + 1;
                q[b++] = n;
            }
        }
        return 60;
    }
};

Level load(const char *file, int n) {
    ifstream in(file);
    string s, a;
    Level l;
    for (int i = 0; i < n; i++) {
        getline(in, a); getline(in, l.name); getline(in, a);
        while (l.name.size() && (l.name.back() == ' ' || l.name.back() == '\r')) l.name.pop_back();
        l.need = atoi(a.substr(5, 3).c_str()); l.lamp = atoi(a.substr(14, 3).c_str());
        memset(l.m, 6, sizeof l.m);
        l.creatures.clear(); l.brock = l.door = 0;
        for (int y = 1; y < 14; y++) {
            getline(in, a);
            for (int x = 1; x < 19; x++) {
                size_t q = CODES.find(x <= (int)a.size() ? a[x - 1] : ':');
                int c = y * 20 + x;
                if (q == 7) { if (l.door) q = 1; else l.door = c; }
                l.m[c] = q == string::npos || q == 8 ? 1 : q;
                if (q == 9) l.brock = c;
                if (q == 10 || q == 11) l.creatures.push_back({c, (int)q});
            }
        }
    }
    return l;
}

struct Node { int parent; char ch; };

int main(int argc, char **argv) {
    if (argc < 4) { cerr << "see the start of solve.cpp\n"; return 2; }
    Level l = load(argv[2], atoi(argv[3]));
    if (string(argv[1]) == "trace") {
        State s; s.start(l);
        for (char *p = argv[4]; *p; p++) {
            s.step(*p);
            printf("%d %d %d %d\n", s.tk, s.cb, s.sum(), s.sc);
            if (argc > 5) for (int c = 20; c < 280; c++) printf("%c%s", s.m[c] < 12 ? CODES[s.m[c]] : "ogp"[s.m[c] - 12], c % 20 == 19 ? "\n" : "");
            if (s.de || s.won) break;
        }
        printf(s.won ? "HOME %d %d %d\n" : "LOST %d %d %d\n", s.tk, s.sc, s.de);
        return 0;
    }
    if (string(argv[1]) == "naive") {
        mt19937 rng(7);
        int won = 0, lost[5] = {0};
        for (int game = 0; game < 200; game++) {
            State s; s.start(l);
            char last = 0;
            for (int t = 0; t < l.lamp * 6 && !s.won && !s.de; t++) {
                double best = 1e9; char move = '.';
                for (char ch : string(".RDLU")) {
                    State a = s; a.step(ch);
                    if (a.won) { move = ch; break; }
                    double v = a.away() + (rng() % 100) * .012 - (a.am > s.am) * 50 - (a.open > s.open) * 100 + (ch == '.') * 1.5 - (ch == last) * .3;
                    if (a.de) v += 500;
                    else { State b = a; b.step(ch); b.step('.'); if (b.de) v += 40; }
                    if (rng() % 25 == 0) v += rng() % 6;
                    if (v < best) best = v, move = ch;
                }
                s.step(last = move);
            }
            if (s.won) won++; else lost[s.de]++;
        }
        printf("%d%% home. Flattened %d, too late %d, caught %d, puffed %d\n", won / 2, lost[1], lost[2] + lost[0], lost[3], lost[4]);
        return 0;
    }
    size_t beam = argc > 4 ? atoi(argv[4]) : 2000;
    mt19937 rng(argc > 5 ? atoi(argv[5]) : 1);
    vector<Node> tree;
    struct Item { State s; int node; double v; };
    vector<Item> now(1), next;
    now[0].s.start(l); now[0].node = -1;
    unordered_set<unsigned long long> seen;
    int best = 0;
    for (int t = 0; t < l.lamp * 6 && !now.empty(); t++) {
        next.clear();
        for (auto &it : now) for (char ch : string(".RDLU")) {
            next.push_back({it.s, 0, 0});
            State &s = next.back().s;
            s.step(ch);
            if (s.won) {
                string way(1, ch);
                for (int n = it.node; n >= 0; n = tree[n].parent) way += tree[n].ch;
                reverse(way.begin(), way.end());
                printf("%s %d %d\n", way.c_str(), s.tk, s.sc);
                return 0;
            }
            if (s.de || !seen.insert(s.key()).second) { next.pop_back(); continue; }
            best = max(best, s.am);
            double v = min(s.am, s.need) * 150. + (s.open ? 150 : 0) + s.kills * 60. - s.away() * 2.;
            next.back().v = v + (rng() % 1000) * .012;
            tree.push_back({it.node, ch});
            next.back().node = tree.size() - 1;
        }
        sort(next.begin(), next.end(), [](const Item &a, const Item &b) { return a.v > b.v; });
        // Not too many alike: a share for each cell and amount of amber
        vector<Item> keep;
        vector<int> n(320 * 128);
        for (auto &it : next) {
            if (keep.size() >= beam) break;
            int &k = n[it.s.cb * 128 + min(it.s.am, 127)];
            if (k++ < (int)beam / 40 + 1) keep.push_back(move(it));
        }
        now.swap(keep);
    }
    printf("NONE %d\n", best);
    return 1;
}
