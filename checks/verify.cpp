// Integer certificate for the middle girths. Run via check.sh.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <vector>

using namespace std;
using SI = vector<int>;

// Costs round downward. Normalised scores round upward and saturate at unit.
using Cost = uint64_t;

constexpr Cost scale = 100000000000000ULL;
constexpr Cost budget_limit = scale / 4 + scale / 10000;
constexpr Cost unit = 1ULL << 50;
constexpr int L = 380, R = 35, count_bound = L / 2 + 2;
constexpr int start[] = {0, 0, 20, 27, 31, 31, R};
Cost charge[2 * L + 1], H[2 * L + 1];
Cost tail[251][L + 2][R];
Cost term[L + 2][count_bound][R];

void verify_condition(bool condition, int line) {
    if (!condition) {
        fprintf(stderr, "Internal check failed at line %d.\n", line);
        exit(2);
    }
}

#define require(x) verify_condition((x), __LINE__)

// A score equal to zero is never multiplied here.
Cost mul2(Cost a, int e) {
    require(a > 0 && e >= 0);
    if (e >= 50 || a > (unit >> e))
        return unit;
    return a << e;
}

void prepare() {
    int length, rates;
    unsigned long long units;
    require(scanf("%d %llu %d", &length, &units, &rates) == 3);
    require(length == L && units == unit && rates == R);
    for (int d = 1; d <= 5; d++)
        for (int r = start[d]; r < start[d + 1]; r++) {
            int dimension, rate;
            require(scanf("%d %d", &dimension, &rate) == 2 && dimension == d && rate > 100);
            for (int z = 1; z <= 250; z++) {
                require(scanf("%llu", &units) == 1 && units <= unit);
                tail[z][L + 1][r] = units;
            }
            for (int l = 5; l <= L + 1; l++) {
                int e;
                require(scanf("%llu %d", &units, &e) == 2 && units > 0 && units < (1ULL << 62) &&
                        e >= 0);
                for (int k = 0; k < count_bound; k++) {
                    int shift = e - k;
                    Cost v = shift <= 0
                                 ? mul2(units, -shift)
                                 : (shift >= 63 ? 1 : (units + (1ULL << shift) - 1) >> shift);
                    term[l][k][r] = min(v, unit);
                }
            }
        }
    for (int i = 1; i <= 2 * L; i++) {
        charge[i] = scale / i;
        H[i] = H[i - 1] + charge[i];
    }
    // A fixed rank i requires i-1 earlier distinct lengths. Relax parity here.
    // The later even lengths admitted below 2*l are bought from the top down.
    for (int z = 1; z <= 250; z++) {
        Cost budget = scale / 1000 * z;
        Cost best[L / 4 + 3][R] = {};
        Cost totals[R];
        copy(tail[z][L + 1], tail[z][L + 1] + R, totals);
        for (int l = L; l >= 5; l--) {
            int k = 0;
            for (int i = min(l - 4, int(budget / charge[l])); i >= 1; i--) {
                require(i < L / 4 + 3);
                Cost paid = H[l] - H[l - i];
                if (paid > budget)
                    continue;
                while (l - 1 - k > l / 2 && paid + charge[2 * l - 2 - 2 * k] <= budget) {
                    paid += charge[2 * l - 2 - 2 * k];
                    k++;
                }
                int bound = k + i - l % 2;
                require(bound >= 0 && bound < count_bound);
                for (int r = 0; r < R; r++) {
                    Cost v = term[l][bound][r];
                    if (v > best[i][r]) {
                        totals[r] += v - best[i][r];
                        best[i][r] = v;
                    }
                }
                k = 0;
            }
            for (int r = 0; r < R; r++)
                tail[z][l][r] = min(unit, totals[r]);
        }
    }
}

// The three-branch tests in BOUND.md. The sorted array d is the set of
// permitted common lengths, possibly restricted to a deeper starting level.
bool sharp(const SI &A, int l, int bound, const int *d, int k) {
    int x = d[0];
    if (x >= l / 2)
        return true;
    require(k >= 2);
    int y = d[1];
    if (y < 2 * x)
        return true;
    auto absent = [&](int m) { return m < bound && !binary_search(A.begin(), A.end(), m); };
    if (absent(3 * l - 4 * x - 2 * y)) {
        if (y == 2 * x + 1)
            return true;
        if (y == 2 * x && ((k >= 3 && d[2] < 2 * y) || absent(3 * l - 2 * x - 4 * y)))
            return true;
    }
    if (!absent(3 * l - 6 * x))
        return false;
    if (y >= l / 2 || y > 2 * x)
        return true;
    require(k >= 3);
    if (d[2] < 2 * y || absent(3 * l - 8 * x))
        return true;
    return sharp(A, l, bound, d + 1, k - 1);
}

struct Data {
    int z, n, even[L + 1], power[L + 1], label[L + 1];
    // even[i] counts the even lengths strictly before the zero-based index i.
    // label[i]=l+1 selects the improved coefficient for even l.
    void compute(const SI &A, int a, Cost B) {
        z = int(B / (scale / 1000)) + 1;
        n = int(A.size());
        require(z >= 1 && z <= 250 && n <= L);
        even[0] = 0;
        for (int i = 0; i < n; i++)
            even[i + 1] = even[i] + (A[i] % 2 == 0);
        int j = 0;
        for (int i = 0; i < n; i++) {
            int l = A[i];
            while (j < n && A[j] < 2 * l)
                j++;
            int k = even[j];
            Cost b = B;
            for (int y = 2 * l - 2; y >= a; y -= 2) {
                if (charge[y] > b)
                    break;
                k++;
                b -= charge[y];
            }
            require(k >= 0 && k < count_bound);
            power[i] = k;
            label[i] = l;
            if (l % 2 || a < 2 * l || k == 1)
                continue;
            int ds[count_bound], c = 0;
            for (int h = j - 1; h >= 0; h--)
                if (A[h] % 2 == 0)
                    ds[c++] = l - A[h] / 2;
            require(c == k);
            if (sharp(A, l, a, ds, c))
                label[i] = l + 1;
        }
    }
    bool check(const SI &A, int p, int a, int D) const {
        Cost values[R];
        int e = even[n] - even[p];
        for (int r = start[D]; r < start[D + 1]; r++) {
            values[r] = mul2(tail[z][min(L + 1, a)][r], e);
        }
        for (int i = p; i < n; i++) {
            int k = power[i] - even[p];
            // Use the full prefix certificate for the sharper bound only before
            // any deletions. The one-even-length refinement is always valid.
            int x = (!p ? label[i] : A[i]);
            if (A[i] % 2 == 0 && k == 1)
                x = A[i] + 1;
            bool ok = false;
            for (int r = start[D]; r < start[D + 1]; r++)
                if (values[r] < unit)
                    ok |= (values[r] += term[x][k][r]) < unit;
            if (!ok)
                return false;
        }
        for (int r = start[D]; r < start[D + 1]; r++)
            if (values[r] < unit)
                return true;
        return false;
    }
};
// A necessary endpoint configuration in a minimal density obstruction.
// Return true only if the configuration is impossible.
bool endpoint_test(const SI &S, int k, int t) {
    require(k > 0 && k <= int(S.size()) && t > 0 && S[0] > 2 * t);
    int g = S[0], M = S[k - 1];
    if (M < 3 * g - 6 * t)
        return true;
    auto in = [&](int n) { return binary_search(S.begin(), S.begin() + k, n); };
    for (int i = 0; i < k; i++) {
        int a = S[i];
        for (int j = i + 1; j < k; j++)
            for (int u = 1; u <= t; u++) {
                int b = S[j];
                if (!in(b - a + 2 * u))
                    continue;
                for (int h = i + 1; h < k; h++)
                    for (int v = 1; v <= t; v++) {
                        int c = S[h];
                        if (!in(c - a + 2 * v))
                            continue;
                        for (int y = 1; y <= t; y++)
                            for (int z = 1; z <= t; z++) {
                                int delta = b - c - y + z + u - v;
                                if (!in(u + v + y + z + abs(delta)))
                                    continue;
                                return false;
                            }
                    }
            }
    }
    return true;
}
#include "rotation.hpp"
#include "crossing.hpp"

map<SI, int> memo;
bool rotation_test(const SI &A, int k, int t) {
    SI B(A.begin(), A.begin() + k);
    B.push_back(-t);
    auto it = memo.find(B);
    if (it != memo.end())
        return it->second;
    Rotate g;
    bool v = g.blocks(A, k, t);
    if (memo.size() < 200000)
        memo[B] = v;
    return v;
}
struct Extra {
    int t;
    SI S;
};
vector<Extra> extra[L + 1];

// A supporting density certificate can be used on any subset of its
// alphabet, provided there is a gap above its largest element.
bool special(const SI &A, int k, int a, int t) {
    for (const auto &row : extra[A[0]]) {
        int K = row.S.back();
        if (row.t < t || K < A[k - 1])
            continue;
        auto stop = upper_bound(A.begin(), A.end(), K);
        if ((stop == A.end() ? a : *stop) <= 2 * K - 2)
            continue;
        if (includes(row.S.begin(), row.S.end(), A.begin(), stop))
            return true;
    }
    return false;
}

// Clear the first k lengths at cost at most 1/(t+1) of all edges.
bool eraseOK(const SI &A, int k, int a, int t) {
    if (special(A, k, a, t))
        return true;

    for (int j = k; j <= int(A.size()); j++) {
        int n = j < int(A.size()) ? A[j] : a;
        if (n > 2 * A[j - 1] - 2 && endpoint_test(A, j, t))
            return true;
    }
    if (A[0] + A[k - 1] - 1 >= a)
        return false;
    Cross cr;
    auto rem = cr.reduce(A, A[k - 1], t, a);
    if (rem.empty() || rem[0] > A[k - 1])
        return true;
    if (rem.size() < A.size() &&
        special(rem, int(upper_bound(rem.begin(), rem.end(), A[k - 1]) - rem.begin()), a, t))
        return true;
    for (int j = 1; j <= int(rem.size()); j++) {
        int n = j < int(rem.size()) ? rem[j] : a;
        if (n > A[k - 1] && n > 2 * rem[j - 1] - 2 &&
            (endpoint_test(rem, j, t) || rotation_test(rem, j, t)))
            return true;
    }
    return false;
}

// Success means a contradiction for every continuation under the budget.
bool passes(const SI &A, int a, Cost B) {
    Data v;
    v.compute(A, a, B);
    if (v.check(A, 0, a, 1))
        return true;
    // A single deletion, then pruning with D=2 or 3.
    for (int t = 3; t >= 2; t--) {
        int D = t == 3 ? 2 : 3;
        for (int k = 1; k <= int(A.size()); k++) {
            int next = k < int(A.size()) ? A[k] : a;
            if (next <= 3 * D + 2)
                continue;
            if (!v.check(A, k, a, D))
                continue;
            if (eraseOK(A, k, a, t))
                return true;
            break;
        }
    }
    // Two successive deletions (t=3, then t=4) leave D=5.
    if (A[0] <= 16 && a > 50) {
        for (int j = 2; j <= int(A.size()); j++) {
            if ((j < int(A.size()) ? A[j] : a) <= 17 || !v.check(A, j, a, 5))
                continue;
            for (int i = 1; i < j; i++) {
                if (A[i] <= 8 || !eraseOK(A, i, a, 3))
                    continue;
                SI later(A.begin() + i, A.end());
                if (eraseOK(later, j - i, a, 4))
                    return true;
            }
            break;
        }
    }
    return false;
}

uint64_t nodes;

void branch(SI &A, Cost B) {
    ++nodes;
    // The lower bound is capped only to keep the conversion to int small.
    int a = max(A.back() + 1, int(min<Cost>(100000, scale / (B + 1))) + 1);
    if (passes(A, a, B))
        return;
    for (int q = a; q <= L; q++) {
        if (q > a && passes(A, q, B))
            return;
        require(B >= charge[q]);
        A.push_back(q);
        branch(A, B - charge[q]);
        A.pop_back();
    }
    if (!passes(A, max(a, L + 1), B)) {
        fputs("Unresolved prefix", stderr);
        for (int x : A)
            fprintf(stderr, " %d", x);
        fprintf(stderr, " with remaining lengths >= %d\n", max(a, L + 1));
        exit(1);
    }
}

void controls() {
    // The Petersen graph has minimum degree three. Its spectrum equals
    // the following alphabet, so the tree test cannot refute it.
    SI petersen = {5, 6, 8, 9};
    Data v;
    v.compute(petersen, 1000, 0);
    require(!v.check(petersen, 0, 1000, 1));

    // Subdivide every edge of the incidence graph of the projective plane
    // of order 7 once. For t=2 it violates the proposed density bound.
    SI plane;
    for (int x = 12; x <= 228; x += 4)
        plane.push_back(x);
    require(!endpoint_test(plane, int(plane.size()), 2));
    require(!rotation_test(plane, int(plane.size()), 2));
    require(!eraseOK(plane, int(plane.size()), 1000, 2));

    // The short prefix requires an additional supporting bound.
    require(!passes({8, 12}, 761, budget_limit - charge[8] - charge[12]));
}

int main() {
    prepare();
    controls();
    int n;
    require(scanf("%d", &n) == 1 && n > 0);
    for (int j = 0; j < n; j++) {
        Extra e;
        int m;
        require(scanf("%d%d", &e.t, &m) == 2 && m > 0 && e.t >= 2);
        for (int i = 0; i < m; i++) {
            int v;
            require(scanf("%d", &v) == 1 && v > 2 * e.t && v <= L);
            require(e.S.empty() || e.S.back() < v);
            e.S.push_back(v);
        }
        extra[e.S[0]].push_back(e);
    }
    require(passes({8, 12}, 761, budget_limit - charge[8] - charge[12]));
    puts("Positive and negative controls passed.");
    uint64_t total = 0;
    for (int g = 7; g <= 67; g++) {
        nodes = 0;
        SI prefix = {g};
        branch(prefix, budget_limit - charge[g]);
        printf("g=%2d OK prefixes=%llu\n", g, (unsigned long long)nodes);
        total += nodes;
        fflush(stdout);
    }
    require(total == 2748465);
    printf("All middle girths passed, %llu prefixes.\n", (unsigned long long)total);
    return 0;
}
