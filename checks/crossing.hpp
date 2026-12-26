struct Cross {
    int K, t, a;
    vector<bool> has;
    bool possible(const SI &S, int L) {
        require(!S.empty() && t > 0 && S.front() > 2 * t);
        if (L + K - 1 >= a)
            return true;
        vector<pair<int, int>> ears;
        int least = K;
        for (int x : S)
            for (int y : S) {
                if (y < x || (x + y - L) % 2)
                    continue;
                int p = (x + y - L) / 2, d = x - p;
                if (p <= 0 || p >= K || d <= 0 || d > L / 2)
                    continue;
                if (p == 1 && d == 1)
                    continue;
                least = min(least, p);
                ears.push_back({p, d});
            }
        int j = 0;
        for (auto [p, d] : ears) {
            if (p + d > K && (p + least >= K || L == S.front()))
                continue;
            if (d <= t)
                return true;
            ears[j++] = {p, d};
        }
        ears.resize(j);
        if (!j)
            return false;
        SI contact(L + 2, 2 * K + 1);
        // A contact path at separation r<d cannot close a selected cycle on this arc.
        for (int x : S)
            if (x > K) {
                for (int y : S) {
                    int r = x - y + L;
                    if (r > 0 && r <= L && r % 2 == 0 && x + y - L >= 4)
                        contact[r / 2] = min(contact[r / 2], (x + y - L) / 2);
                }
                for (int r = 1; r <= L / 2 && L + x - 2 * r >= a; r++)
                    if (x - r >= 2)
                        contact[r] = min(contact[r], x - r);
            }
        for (int r = 1; r <= L / 2; r++)
            contact[r] = min(contact[r], max(2, a - r));
        auto in = [&](int q) { return q >= a || has[q]; };
        for (auto [p, d] : ears) {
            int gap = 0;
            for (int r = 1; r < d; r++) {
                bool works = false;
                for (auto [q, e] : ears)
                    if (e >= d) {
                        if (contact[r] + contact[d - r] <= p + 2 * q - 2) {
                            works = true;
                            break;
                        }
                        for (int y : {r + e, L + r - e})
                            if (in(p + q + r + y - d) && in(p + q + L - r - y + d))
                                works = true;
                        if (works)
                            break;
                    }
                if (works)
                    gap = 0;
                else
                    gap++;
                if (gap == t)
                    break;
            }
            if (gap < t)
                return true;
        }
        return false;
    }
    SI reduce(const SI &S, int cutoff, int T, int A) {
        K = cutoff;
        t = T;
        a = A;
        SI out = S;
        has.assign(S.back() + 2 * K + 2, false);
        for (int z : out)
            has[z] = true;
        size_t old;
        do {
            old = out.size();
            for (int i = int(out.size()) - 1; i >= 0; i--)
                if (!possible(out, out[i])) {
                    has[out[i]] = false;
                    out.erase(out.begin() + i);
                }
        } while (old != out.size() && !out.empty() && out[0] <= K);
        return out;
    }
};
