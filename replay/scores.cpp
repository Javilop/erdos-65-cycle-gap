// Optional binding to the original C.4 arithmetic, no deletion code.
#include "envelope.hpp"

static U rows = 0;
static void check(Word& P, U balance) {
    int delta, D, skip;
    require(bool(cin >> delta >> D >> skip), "incomplete score trace");
    int n = int(P.size());
    int lo = max(P.back()+1, int(min<U>(C+1, 1 + Q/(balance+1))));
    require(0 <= delta && delta <= C+1-lo, "bad split");
    int a = lo+delta;
    require(D == 1 || D == 2 || D == 3 || D == 5, "invalid D");
    require(0 <= skip && skip <= n && (D == 1) == (skip == 0), "skip");
    require((skip == n ? a : P[skip]) > 3*D+2, "pruning girth");
    require(Estimate(P,a,balance).prove(skip,D), "C.4 score failed");
    ++rows;
    for (int q = lo; q < a; ++q) {
        require(charge(q) <= balance, "price exceeds balance");
        P.push_back(q);
        check(P,balance-charge(q));
        P.pop_back();
    }
}

int main() try {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    init();
    for (int g = 7; g <= 67; ++g) {
        Word P{g};
        check(P,PRICE-charge(g));
    }
    cin >> ws;
    require(cin.eof() && rows == 2576295, "trace length");
    cout << "PASS C.4 scores 7..67 rows=" << rows << '\n';
} catch (const exception& e) {
    cerr << "FAIL " << e.what() << " at row " << rows+1 << '\n';
    return 1;
}
