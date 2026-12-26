#include "envelope.hpp"

// Small independent recomputation targets, including finite/infinite cutoffs.
int main() {
    init();
    for(auto [d,l]:{pair{1,194},pair{1,176},pair{2,132},pair{3,120},pair{5,109}}) {
        bool seen=false;
        for(auto& rate:grid[d])if(rate.lam==l) {
            seen=true;
            for(int z:{0,1,7,23,48,97,145,221,256})
                for(int a:{9,71,219,393,415,416,417})
                    cout<<d<<' '<<l<<' '<<z<<' '<<a<<' '<<rate.tail(z)[a]<<'\n';
        }
        require(seen,"spot rate missing");
    }
}
