#pragma once
// Paths in Q with chord interiors suppressed. For each requested pair insert
// its endpoints into the path of distinguished positions, then enumerate
// all vertex-simple routes in the resulting graph on at most seven vertices.
struct Sketch {
    int tail;
    Word fixed;
    vector<array<int,3>> extra;
    explicit Sketch(const Pattern& f):tail(max(f.L,f.R)),fixed({0,f.p-f.v,f.p,f.L,f.R}){
        sort(fixed.begin(),fixed.end());
        fixed.erase(unique(fixed.begin(),fixed.end()),fixed.end());
    }
    template<class P> bool every(int source,int target,P accept) const {
        Word V=fixed;
        V.push_back(source);V.push_back(target);
        sort(V.begin(),V.end());
        V.erase(unique(V.begin(),V.end()),V.end());
        auto id=[&](int x){return int(lower_bound(V.begin(),V.end(),x)-V.begin());};
        int adj[7][7]={},degree[7]={};
        auto join=[&](int i,int j,int w){
            require(degree[i]<7&&degree[j]<7&&i!=j,"sketch edge");
            adj[i][degree[i]++]=w*8+j;
            adj[j][degree[j]++]=w*8+i;
        };
        for(int i=1;i<int(V.size());++i) join(i-1,i,V[i]-V[i-1]);
        for(auto e:extra)join(id(e[0]),id(e[1]),e[2]);
        int dest=id(target);
        auto visit=[&](auto&& self,int x,unsigned seen,int cost)->bool {
            if(x==dest)return accept(cost);
            seen|=1U<<x;
            for(int j=0;j<degree[x];++j){
                int y=adj[x][j]%8;
                if(!(seen&(1U<<y))&&!self(self,y,seen,cost+adj[x][j]/8))return false;
            }
            return true;
        };
        return visit(visit,id(source),0,0);
    }
    bool record(int i,int j,int w,const Word& S){
        if(!every(i,j,[&](int d){return has(S,d+w);}))return false;
        extra.push_back({i,j,w});return true;
    }
    using Mask=unsigned __int128;
    Mask outside(int i,int j,Mask allowed) const {
        if(i>j)swap(i,j);
        Mask rout=(allowed>>(j-i))&~Mask(1);
        for(auto c:extra) if(i<c[1]&&c[0]<j) {
            // Path i to c[0], chord, c[1] to j is simple.
            int d=abs(i-c[0])+c[2]+abs(c[1]-j);
            rout &= d<128 ? allowed>>d:0;
        }
        if(!rout)return 0;
        every(i,j,[&](int d){
            rout &= d<128 ? allowed>>d:0;
            return rout!=0;
        });
        return rout;
    }
};
using Mask=Sketch::Mask;
static int first_bit(Mask x){
    return U(x)?__builtin_ctzll(U(x)):64+__builtin_ctzll(U(x>>64));
}
static bool tripod(Mask a,Mask b,Mask c) {
    for(Mask i=a;i;i&=i-1)for(Mask j=b;j;j&=j-1)for(Mask k=c;k;k&=k-1){
        int x=first_bit(i),y=first_bit(j),z=first_bit(k);
        if((x+y+z)%2==0&&2*max({x,y,z})<x+y+z)return true;
    }
    return false;
}
static bool possible_bridge(const Word& S,int t,const Pattern& f) {
    int g=S.front(),M=S.back(),L=max(f.L,f.R);
    Sketch Q0(f);
    if(!Q0.record(0,f.p,f.u,S)||!Q0.record(0,f.L,f.y,S)||
       !Q0.record(f.p-f.v,f.R,f.z,S))return false;
    int a=f.p-f.v;
    Word V;
    for(int x=0;x<=L;++x) if(x<=a||x>=f.p)V.push_back(x);
    int threshold=g+(g+1)/2-2*t;
    require(M<128,"bridge mask");
    Mask allowed=0;
    for(int q:S)allowed|=Mask(1)<<q;
    Mask easy=((Mask(1)<<(t+1))-1) | (threshold>=128?0:~Mask(0)<<threshold);
    vector<Mask> table((L+1)*(L+1));
    auto at=[&](int i,int j)->Mask{
        if(i==j)return 0;
        if(i>j)swap(i,j);
        Mask& stored=table[i*(L+1)+j];
        if(!stored)stored=Q0.outside(i,j,allowed)|1;
        return stored&~Mask(1);
    };
    for(;;) {
        Word live;
        for(int x:V){
            if(!live.empty()&&x-live.back()>t)return false;
            if(has(Q0.fixed,x)){live.push_back(x);continue;}
            bool found=false;
            for(int y:V) if(at(x,y)){
                if(at(x,y)&easy){found=true;break;}
                for(int z:V) if(z>y && at(x,z) && at(y,z) &&
                    tripod(at(x,y),at(x,z),at(y,z))){found=true;break;}
                if(found)break;
            }
            if(found) live.push_back(x);
        }
        for(int j=1;j<int(live.size());++j)if(live[j]-live[j-1]>t)return false;
        if(live.size()==V.size()) break;
        swap(live,V);
    }
    if(M<f.B+g-2*t && f.u+f.y+V[1]>2*t+1)return false;
    auto it=lower_bound(V.begin(),V.end(),a);
    if(M<f.C0+g-2*t && f.v+f.z+(a-*prev(it))>2*t+1)return false;
    return true;
}
