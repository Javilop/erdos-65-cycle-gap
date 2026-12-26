#pragma once
// Appendix B.3. Weights of inserted chords are represented by padding -1s
// between their endpoints on the rotated path. The certification routine
// tests each original interval plus old chords by walking simple paths.
struct Rotate {
    const Word& S;
    int t,h,M,spareEnd=0;
    vector<array<int,3>> chords;
    vector<bool> seen;
    int remaining=4000;
    Rotate(const Word& s,int par):S(s),t(par),h((S.front()-1)/(2*t)),M(S.back()),seen(M+1){}
    bool all_routes(int x,int y,int u) {
        // Original interval must close a legal cycle.
        if(!has(S,abs(x-y)+u))return false;
        Word V={x,y};
        for(auto c:chords) {
            V.push_back(c[0]);V.push_back(c[1]);
        }
        sort(V.begin(),V.end());
        V.erase(unique(V.begin(),V.end()),V.end());
        int n=int(V.size());
        require(n<60,"path state");
        auto id=[&](int w){return int(lower_bound(V.begin(),V.end(),w)-V.begin());};
        int links[60][8]={},cnt[60]={};
        auto join=[&](int i,int j,int cost){
            require(i!=j&&cnt[i]<8&&cnt[j]<8,"route");
            links[i][cnt[i]++]=cost*64+j;
            links[j][cnt[j]++]=cost*64+i;
        };
        for(int i=1;i<n;++i)join(i-1,i,V[i]-V[i-1]);
        for(auto c:chords)join(id(c[0]),id(c[1]),c[2]);
        int dest=id(y);
        auto dfs=[&](auto&& self,int r,U done,int len)->bool{
            if(r==dest)return has(S,len+u);
            done|=U(1)<<r;
            for(int j=0;j<cnt[r];++j){
                int z=links[r][j]%64;
                if(!(done&(U(1)<<z)) && !self(self,z,done,len+links[r][j]/64))return false;
            }
            return true;
        };
        return dfs(dfs,id(x),0,0);
    }
    bool next(const Word& path,int blocked,int depth){
        if(!remaining--)return true; // cap means inconclusive
        int x=path[0];
        if(depth==h && x==spareEnd)return true;
        for(int L:S)for(int u=1;u<=t;++u){
            int r=L-u;
            int y=path[r];
            if(y<0||y==x||y==blocked|| (depth<h&&seen[y]))continue;
            if(!all_routes(x,y,u))continue;
            if(depth==h)return true;
            for(int v=1;v<=t;++v){
                int z=path[r-v];
                if(z<0||seen[z]||abs(z-y)!=v||int(path.size())+u-v<M+1)continue;
                bool clean=true;
                for(int i=r-v+1;i<r;++i)if(path[i]<0)clean=false;
                if(!clean)continue;
                Word rotated(path.begin(),path.begin()+r-v+1);
                reverse(rotated.begin(),rotated.end());
                rotated.insert(rotated.end(),u-1,-1);
                rotated.insert(rotated.end(),path.begin()+r,path.end());
                chords.push_back({x,y,u});
                seen[y]=seen[z]=true;
                if(next(rotated,y,depth+1))return true;
                seen[y]=seen[z]=false;
                chords.pop_back();
            }
        }
        return false;
    }
    bool possible(){
        for(int A:S)for(int B:S)if(A<B)for(int u=1;u<=t;++u){
            if(!has(S,B-A+2*u))continue;
            int a=A-u;
            for(int y=1;y<=t;++y){
                int b=B-y;
                if(b<=a)continue;
                spareEnd=b;
                chords={{0,a,u},{0,b,y}};
                for(int v=1;v<=u;++v){
                    int z=a-v;
                    Word path;
                    for(int i=z;i>=0;--i)path.push_back(i);
                    path.insert(path.end(),u-1,-1);
                    for(int i=a;i<=M;++i)path.push_back(i);
                    seen[0]=seen[a]=seen[z]=true;
                    if(next(path,a,1))return true;
                    seen[0]=seen[a]=seen[z]=false;
                }
            }
        }
        return false;
    }
};
