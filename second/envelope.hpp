#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <set>
#include <stdexcept>
#include <tuple>
#include <vector>
using U = std::uint64_t;
using Wide = unsigned __int128;
using Word = std::vector<int>;
using namespace std;
constexpr int C = 416, J = 180, Z = 1024;
constexpr U ONE=U(1)<<60, Q=10000000000000ULL, PRICE=Q/4+Q/10000;
static_assert(105*(Q/C)>PRICE);
constexpr int RANK=104;
constexpr U charge(int l){ return Q/U(l); }
void require(bool ok, const char* text) { if(!ok) throw runtime_error(text); }
U sat(U a,U b){ return min(ONE,a+b); }
U grow(U a,int k){ return (k>=60 || a>=(ONE>>k))? ONE : a<<k; }
struct Coeff {
    U m;
    int j;
    U norm(int k) const {
        // Upward-rounded m/2^j times 2^k in units of 2^-60.
        int s=j-60-k;
        if(s<=0) return grow(m,-s);
        if(s>=64) return 1;
        return min(ONE, U(1)+((m-1)>>s));
    }
};
array<U,2*C+1> prices{}, evenPrices{};
struct RankCase { int16_t l,i,k; };
array<vector<RankCase>,Z/4+1> choices;
array<bool,Z/4+1> made{};
void ranks(int z) {
    if(made[z]) return;
    made[z]=true;
    U cap=U(z)*(Q/Z); // Q divisible by Z.
    static_assert(Q%Z==0);
    for(int l=C;l>=7;--l){
        int q=(l-1)/2;
        for(int i=1;i<=min(l,RANK);++i){
            U paid=prices[l]-prices[l-i];
            if(paid>cap) break;
            while(q && evenPrices[2*l-2]-evenPrices[2*l-2-2*q]>cap-paid) --q;
            int k=i-1+(l%2==0)+q;
            choices[z].push_back({int16_t(l),int16_t(i),int16_t(k)});
        }
    }
}
using Row=array<U,C+2>;
struct Rate {
    int D, lam;
    array<Coeff,C+J+1> light{}, heavy{};
    array<U,J/2+1> factor{};
    map<int,Row> cache;
    U infinite(int z) const {
        // c is at most 2b - 2b^2 + 4b^3/3. Use w/J >= c.
        U den=3ULL*Z*Z*Z;
        U num=2ULL*z*(3ULL*Z*Z-3ULL*z*Z+2ULL*z*z);
        int w=int((J*num+den-1)/den);
        if(w>J/2 || !factor[w]) return ONE;
        U cycle=0;
        for(int l=C+1;l<=C+J;++l)
            cycle=sat(cycle,heavy[l].norm(w*l/J));
        Wide full=(Wide(cycle)*factor[w]+((U(1)<<24)-1))>>24;
        return U(min<Wide>(ONE,full));
    }
    const Row& tail(int z){
        auto [p,fill]=cache.try_emplace(z);
        Row& r=p->second;
        if(!fill) return r;
        U rem=infinite(z);
        if(rem==ONE){r.fill(ONE);return r;}
        ranks(z);
        array<U,RANK+1> best{};
        Wide sum=rem;

        r[C+1]=rem;
        // A rank-i candidate ending at l >= a+i-1 requires l-i+1 >= a.
        // Store maxima at all lower bounds by propagating the exact conditions.
        array<vector<pair<int,U>>,C+1> event;
        for(const auto& item:choices[z]){
            auto [l,i,k]=item;
            int cut=l-i+1;
            if(cut>=7) event[cut].emplace_back(i,heavy[l].norm(k));
        }
        for(int a=C;a>=7;--a){
            for(auto [i,val]:event[a]) if(val>best[i]) {
                sum+=val-best[i];
                best[i]=val;
            }
            r[a]=U(min<Wide>(ONE,sum));
            if(sum>=ONE){fill_n(r.begin(),a,ONE);break;}
        }
        return r;
    }
};
array<vector<Rate>,6> grid;
void init(){
    for(int i=1;i<=2*C;++i){
        prices[i]=prices[i-1]+charge(i);
        evenPrices[i]=evenPrices[i-1]+(i%2?0:charge(i));
    }
    ifstream in("bounds.dat");
    int c,j; U one;
    require(bool(in>>c>>j>>one) && c==C && j==J && one==ONE,"bounds.dat header");
    int d,num;
    while(in>>d>>num){
        require((d==1||d==2||d==3||d==5)&&num>100&&num<200,"bad rate");
        grid[d].emplace_back();
        Rate& v=grid[d].back();
        v.D=d;v.lam=num;
        for(int l=5;l<=C+J;++l) for(Coeff* t:{&v.light[l],&v.heavy[l]}) {
            require(bool(in>>t->m>>t->j) && t->m>0 && t->m<(U(1)<<62)
                && t->j>0 && t->j<1024,"coefficient");
        }
        for(U& f:v.factor) require(bool(in>>f)&&f<(U(1)<<40),"factor");
    }
    require(in.eof()&&!grid[1].empty(),"rates absent");
}
bool has(const Word& a, int v){return binary_search(a.begin(),a.end(),v);}
struct Letter {int l,k; bool refined;};
struct Estimate {
    Word S;
    int a,z;
    U balance;
    vector<Letter> data;
    vector<int> evens;
    bool improved(int l,const Word& cuts,size_t start) const {
        int x=cuts[start];
        if(2*x>=l) return true;
        if(start+1>=cuts.size())return false;
        int y=cuts[start+1];
        bool close=start+2<cuts.size()&&cuts[start+2]<2*y;
        auto absent=[&](int v){return v<a && !has(S,v);};
        if(y<2*x) return true;
        if(absent(3*l-6*x)){
            if(2*y>=l||y>2*x||close||absent(3*l-8*x))return true;
            if(y==2*x && improved(l,cuts,start+1))return true;
        }
        if(!absent(3*l-4*x-2*y))return false;
        return y==2*x+1 || (y==2*x && (close||absent(3*l-2*x-4*y)));
    }
    Estimate(const Word& p,int lower,U cost):S(p),a(lower),balance(cost){
        z=int((cost+(Q/Z)-1)/(Q/Z));
        require(0<=z&&z<=Z/4&&7<=a&&a<=C+1,"envelope outside grid");
        evens.push_back(0);
        for(int l:S){
            evens.push_back(evens.back()+(l%2==0));
            int k=0;
            for(int q:S) if(q<2*l && !(q%2))++k;
            U room=balance;
            for(int q=2*l-2;q>=a && charge(q)<=room;q-=2){
                room-=charge(q);
                ++k;
            }
            bool refined=false;
            if(l%2==0 && a>=2*l && k>1){
                Word cuts;
                for(auto it=S.rbegin();it!=S.rend();++it)
                    if(!(*it%2)&&*it<2*l)cuts.push_back(l-*it/2);
                refined=improved(l,cuts,0);
            }
            data.push_back({l,k,refined});
        }
    }
    bool prove(int skip,int D){
        const int E=evens.back()-evens[skip];
        for(auto& rate:grid[D]){
            U score=0;
            for(int i=skip;i<int(S.size());++i){
                auto [l,k,ref]=data[i];
                k-=evens[skip];
                bool ok=l%2 || k==1 || (!skip && ref);
                score=sat(score,(ok?rate.light:rate.heavy)[l].norm(k));
                if(score>=ONE)break;
            }
            if(score<ONE && score+grow(rate.tail(z)[a],E)<ONE) return true;
        }
        return false;
    }
};
