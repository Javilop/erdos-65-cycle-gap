#pragma once
#include "envelope.hpp"

// B.2. A longest path with least first fundamental weight.
struct Pattern { int A,B,C0,u,v,y,z,p,L,R; };
template<class Callback> bool endpoint(const Word& S, int t, Callback keep) {
    const int g=S.front(), M=S.back();
    require(2*t<g,"girth for density");
    const int steps=(g-1)/(2*t);
    if(M<3*g-6*t || M<steps*(g-t*(steps+1))+1)return false;
    for(int A:S) {
        vector<pair<int,int>> choices;
        for(int B:S) if(B>A)
            for(int u=1;u<=t;++u) if(has(S,B-A+2*u))
                choices.emplace_back(B,u);
        for(auto [B,u]:choices)for(auto [C0,v]:choices) {
            const int p=A-u;
            for(int y=1;y<=t;++y)for(int z=1;z<=t;++z) {
                int L=B-y, R=p+C0-A+v-z;
                if(L<=p||R<=p)continue;
                int q=y+z+abs(L-R);
                if(!has(S,u+v+q)||!has(S,p-v+q))continue;
                if(keep(Pattern{A,B,C0,u,v,y,z,p,L,R})) return true;
            }
        }
    }
    return false;
}
bool allow(const Word& s,int a,int x) {return x>=a||has(s,x);}
struct Ear {int p,d;};
bool switched(const Word& s,int a,int t,int K,int L) {
    if(L+K-1>=a)return true;
    vector<Ear> raw;
    int least=K;
    for(int x:s) for(int y:s){
        if(y<x || (x+y-L)%2) continue;
        int p=(x+y-L)/2,d=x-p;
        if(p<1||p>=K||d<1||2*d>L||(d==1&&p==1))continue;
        raw.push_back({p,d});
        least=min(least,p);
    }
    vector<Ear> ears;
    for(auto e:raw){
        if(e.p+e.d>K && (L==s.front()||e.p+least>=K))continue;
        if(e.d<=t)return true;
        ears.push_back(e);
    }
    if(ears.empty())return false;
    vector<int> route(L+1);
    auto contact=[&](int j) {
        if(!route[j]) {
            int length=max(2,K+1-j);
            while(length<=2*K && !(allow(s,a,j+length)&&allow(s,a,L-j+length)))++length;
            route[j]=length;
        }
        return route[j];
    };
    for(auto [p,d]:ears){
        int empty=0;
        for(int r=1;r<d;++r){
            bool possible=false;
            for(auto [q,e]:ears) if(e>=d) {
                auto crossing=[&](int y){
                    return allow(s,a,p+q+r+y-d) && allow(s,a,p+q+L-r-y+d);
                };
                if(crossing(r+e)||crossing(L+r-e)||contact(r)+contact(d-r)<=p+2*q-2) {
                    possible=true;break;
                }
            }
            if(possible)empty=0; else ++empty;
            if(empty==t)break;
        }
        if(empty<t)return true;
    }
    return false;
}
#include "bridge.hpp"
#include "path.hpp"
static map<pair<Word,int>,bool> cache;
bool density(const Word& s,int t) {
    if(!endpoint(s,t,[](const Pattern&){return true;}))return true;

    auto key=make_pair(s,t);
    if(auto it=cache.find(key);it!=cache.end())return it->second;
    bool ok=!Rotate(s,t).possible() || (s.back()<=120 && !endpoint(s,t,[&](const Pattern& p){return possible_bridge(s,t,p);}));
    cache.emplace(key,ok);
    return ok;
}
bool delete_prefix(Word s,int a,int K,int t) {
    require(s.size()&&2*t<s.front()&&K>=s.front(),"deletion precondition");
    // All lengths longer than our known prefix are still possible from a onwards.
    for(;;) {
        if(s.empty()||s.front()>K)return true;
        for(int j=0;j<int(s.size());++j) {
            int M=s[j], after=j+1==int(s.size())?a:s[j+1];
            if(after<=K || after<=2*M-2)continue;
            if(density(Word(s.begin(),s.begin()+j+1),t))return true;
        }
        bool changed=false;
        for(int j=0;j<int(s.size());++j){
            if(!switched(s,a,t,K,s[j])){
                s.erase(s.begin()+j);
                changed=true;
                break;
            }
        }
        if(!changed)return false;
    }
}
