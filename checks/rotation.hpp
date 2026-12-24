struct Rotate {
    SI S;
    int K, t, g, H;
    int count = 0, limit;
    int chord[512], wt[512];
    bool visit[512], used[512], allowed[1024];
    unsigned allowed_weights[512];
    int spare = -1, weight = 0;
    void paths(int x, int len, unsigned *legal) {
        visit[x] = true;
        // Only increments of at most t are needed to turn a path into a cycle
        legal[x] &= len >= K ? 0 : allowed_weights[len];
        if (x > 0 && !visit[x - 1])
            paths(x - 1, len + 1, legal);
        if (x < K && !visit[x + 1])
            paths(x + 1, len + 1, legal);
        if (chord[x] >= 0 && !visit[chord[x]])
            paths(chord[x], len + wt[x], legal);
        if (spare >= 0) {
            if (x == 0 && !visit[spare])
                paths(spare, len + weight, legal);
            if (x == spare && !visit[0])
                paths(0, len + weight, legal);
        }
        visit[x] = false;
    }
    bool possible(const SI &P, int i, int banned = -2) {
        // On exhaustion we retain the candidate. A timeout cannot rule it out.
        if (++count > limit)
            return true;
        int root = P[0];
        if (i == H && root == spare)
            return true;
        // Every recursion level has its own mask. Visiting a child cannot
        // invalidate the untried choices of its parent.
        unsigned legal[512];
        fill(legal, legal + K + 1, ~0u);
        paths(root, 0, legal);
        for (int l : S)
            for (int u = 1; u <= t; u++) {
                int a = l - u;
                if (a >= (int)P.size())
                    continue;
                int p = P[a];
                if (p < 0 || p == banned || !(legal[p] >> u & 1))
                    continue;
                if (i == H)
                    return true;
                if (used[p])
                    continue;
                for (int v = 1; v <= t; v++) {
                    if (int(P.size()) + u - v < K + 1)
                        continue;
                    int x = P[a - v];
                    if (x < 0 || used[x] || abs(x - p) != v)
                        continue;
                    bool ok = true;
                    for (int s = 1; s < v; s++)
                        if (P[a - s] < 0 || used[P[a - s]])
                            ok = false;
                    if (!ok)
                        continue;
                    SI Q(P.begin(), P.begin() + a - v + 1);
                    reverse(Q.begin(), Q.end());
                    for (int z = 1; z < u; z++)
                        Q.push_back(-1);
                    Q.insert(Q.end(), P.begin() + a, P.end());
                    used[p] = used[x] = true;
                    chord[root] = p;
                    chord[p] = root;
                    wt[p] = wt[root] = u;
                    if (i == 0) {
                        // Rotate first around the earliest chord. A second chord from
                        // endpoint 0 must also be present. Keep it throughout the search.
                        for (int B : S)
                            if (B > l && allowed[B - l + 2 * u])
                                for (int y = 1; y <= t; y++) {
                                    spare = B - y;
                                    weight = y;
                                    if (possible(Q, i + 1, p))
                                        return true;
                                    spare = -1;
                                }
                    } else if (possible(Q, i + 1, p))
                        return true;
                    used[p] = used[x] = false;
                    chord[root] = chord[p] = -1;
                }
            }
        return false;
    }
    bool blocks(const SI &A, int k, int T, int cap = 8000) {
        S.assign(A.begin(), A.begin() + k);
        K = S.back();
        g = S.front();
        t = T;
        H = (g - 1) / (2 * t);
        limit = cap;
        count = 0;
        if (K < H * (g - t * (H + 1)) + 1)
            return true;
        if (K >= 500 || H <= 1)
            return false;
        require(g > 2 * t && t <= 4);
        fill(chord, chord + K + 1, -1);
        fill(visit, visit + K + 1, false);
        fill(used, used + K + 1, false);
        fill(allowed, allowed + K + 1, false);
        used[0] = true;
        for (int l : S)
            allowed[l] = true;
        for (int d = 0; d < K; d++) {
            allowed_weights[d] = 0;
            for (int u = 1; u <= t; u++)
                if (d + u <= K && allowed[d + u])
                    allowed_weights[d] |= 1u << u;
        }
        SI P;
        for (int i = 0; i <= K; i++)
            P.push_back(i);
        return !possible(P, 0);
    }
};
