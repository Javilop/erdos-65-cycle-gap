#include "delete.hpp"

struct Stats {U visits=0,probes=0,uncovered=0,partitions=0;int maxDepth=0; array<U,6> used{};};
Stats stats;
U cap=1;
int splitLimit=C;
bool force(Estimate& e){
    ++stats.probes;
    if(e.prove(0,1)){++stats.used[1];return true;}
    const int n=int(e.S.size());
    auto next=[&](int count){return count==n?e.a:e.S[count];};
    for(int j=1;j<=n;++j) {
        for(auto [t,D]:{pair<int,int>(3,2),pair<int,int>(2,3)}) {
            if(next(j)<=3*D+2)continue;
            if(e.prove(j,D)&&delete_prefix(e.S,e.a,e.S[j-1],t)){++stats.used[D];return true;}
        }
    }
    for(int j=2;j<=n;++j){
        if(next(j)<=17||!e.prove(j,5))continue;
        for(int i=1;i<j;++i)if(next(i)>8){
            if(!delete_prefix(e.S,e.a,e.S[i-1],3))continue;
            if(delete_prefix(Word(e.S.begin()+i,e.S.end()),e.a,e.S[j-1],4)){++stats.used[5];return true;}
        }
    }
    return false;
}
bool walk(Word& s,U bal) {
    ++stats.visits;
    stats.maxDepth=max(stats.maxDepth,int(s.size()));
    const int a=max(s.back()+1,int(min<U>(C+1,Q/(bal+1)+1)));
    auto trial=[&](int start){Estimate e(s,start,bal);return force(e);};
    if(trial(a)) return true;
    int hi=splitLimit+1,lo=a;
    if(a>=hi||!trial(hi)){
        ++stats.uncovered;
        if(stats.uncovered<=cap){
            cout<<"OPEN ";
            for(int q:s)cout<<q<<' ';
            cout<<" >= "<<max(hi,a)<<'\n'<<flush;
        }
        return stats.uncovered<cap;
    }
    while(hi>lo+1){
        int mid=(hi+lo)/2;
        if(trial(mid))hi=mid;else lo=mid;
    }
    ++stats.partitions;
    for(int q=a;q<hi;++q) {
        require(charge(q)<=bal,"invalid child");
        s.push_back(q);
        if(!walk(s,bal-charge(q)))return false;
        s.pop_back();
    }
    return true;
}
void controls() {
    // The three graph controls are mathematically realizable. No legal input
    // may turn any of them into an exclusion.
    Estimate petersen({5,6,8,9},10,0);
    require(!petersen.prove(0,1),"Petersen score");
    Word complete{6,8,10,12,14,16}, plane;
    for(int q=12;q<=228;q+=4)plane.push_back(q);
    for(const auto& graph:{complete,plane}) {
        require(endpoint(graph,2,[](const Pattern&){return true;}),"subdivision endpoint");
        require(Rotate(graph,2).possible(),"subdivision rotation");
        require(!density(graph,2),"subdivision density");
        require(!delete_prefix(graph,1000,graph.back(),2),"subdivision deletion");
    }
    require(endpoint(complete,2,[&](const Pattern& p){return possible_bridge(complete,2,p);}),
        "subdivision bridge");
    require(delete_prefix({7},13,7,3),"singleton necessary deletion");
    for(int t=1;t<=4;++t)for(int g=2*t+1;g<=67;++g)
        require(density({g},t),"singleton necessary density");
    cout<<"controls passed"<<endl;
}
int main(int argc,char** argv){
    init();
    controls();
    if(argc==2 && string(argv[1])=="--controls")return 0;
    int start=argc>1?stoi(argv[1]):7;
    int stop=argc>2?stoi(argv[2]):67;
    if(argc>3)cap=stoull(argv[3]);
    if(argc>4)splitLimit=stoi(argv[4]);
    require(7<=start&&start<=stop&&stop<=67&&cap>0&&67<=splitLimit&&splitLimit<=C,"limits");
    bool okay=true;
    U nodes=0,splits=0,probes=0;
    for(int g=start;g<=stop;g++){
        stats=Stats{};
        Word p={g};
        walk(p,PRICE-charge(g));
        cout<<"g="<<g<<" nodes="<<stats.visits<<" splits="<<stats.partitions
            <<" probes="<<stats.probes<<" depth="<<stats.maxDepth
            <<" D="<<stats.used[1]<<","<<stats.used[2]<<","<<stats.used[3]<<","<<stats.used[5]
            <<" unresolved="<<stats.uncovered<<'\n'<<flush;
        if(stats.uncovered) okay=false;
        if(!stats.uncovered){
            U good=stats.used[1]+stats.used[2]+stats.used[3]+stats.used[5];
            require(good>=stats.visits,"missing terminal certificates");
        }
        nodes+=stats.visits;
        splits+=stats.partitions;
        probes+=stats.probes;
    }
    cout<<(okay?"PASS ":"INCOMPLETE ")<<start<<".."<<stop<<" nodes="<<nodes
        <<" splits="<<splits<<" probes="<<probes<<endl;
    return okay?0:1;
}
