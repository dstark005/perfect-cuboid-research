// The flat square class was intentionally skipped by the old direct run.
// Enumerate every surviving allocation for that class on the prior rows.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main direct_old_main
#include "cuboid_cosine_direct.cpp"
#undef main
#pragma GCC diagnostic pop
using Wide=__int128_t;
string decimal(Wide n){
    if(n<0)return "-"+decimal(-n);
    if(n<10)return string(1,char('0'+n));
    return decimal(n/10)+char('0'+(n%10));
}
using Eight=array<Wide,8>;
struct ExtraRow: Row{
    using Row::Row;
    vector<Eight> output;
    void recurse(I m,const vector<int>& q,int i,Four l,Four w){
        if(i<int(q.size())){
            I p=q[i];
            for(int j=0;j<4;j++){
                int k=A%p==0?(j^1):j;
                l[j]*=p;w[k]*=p;
                recurse(m,q,i+1,l,w);
                l[j]/=p;w[k]/=p;
            }
            return;
        }
        for(int L:{0,1,2,4,8,12}){
            if((__builtin_popcount(unsigned(L))%2)!=(m%2==0))continue;
            for(int W:{0,1,2,4,8,12}){
                if((__builtin_popcount(unsigned(W))%2)!=(m%2==0))continue;
                if(A%2 && ((W==12)==(L==12)))continue;
                Four u=l,v=w;
                for(int j=0;j<4;j++){
                    if((L>>j)&1)u[j]*=2;
                    if((W>>j)&1)v[j]*=2;
                }
                for(I e:es){
                    if(A%2 && (L==12)!=(e%2==0))continue;
                    if(match(m,u,v,e))output.push_back({u[0],u[1],u[2],u[3],-Wide(v[0])*e,Wide(v[1])*e,Wide(v[2])*e,-Wide(v[3])*e});
                }
            }
        }
    }
    void all(){
        vector<int> q;
        for(int p:fa)if(p!=2 && flat%p==0)q.push_back(p);
        for(int p:fb)if(flat%p==0)q.push_back(p);
        es=divisorsM(M);
        recurse(flat,q,0,{1,1,1,1},{1,1,1,1});
    }
};

int main(int argc,char** argv){
    const double t=omp_get_wtime();
    init(1000000);
    vector<pair<I,I>> rows;
    ifstream f("cuboid_cosine_labels.txt");string l;getline(f,l);
    while(getline(f,l)){
        istringstream line(l);
        I a,b,m,d,p,r,flat;string roles,pass;
        line>>a>>b>>m>>d>>roles>>p>>r>>flat>>pass;
        if(flat && r>=2)rows.emplace_back(a,b);
    }
    assert(rows.size()==2374);
    if(argc==2){
        assert(string(argv[1])=="complement");
        sort(rows.begin(),rows.end());
        vector<pair<I,I>> rest;
        for(I u=2;u*u<100000;u++)for(I v=1+(u&1);v<u;v+=2){
            I B=u*u+v*v;
            if(B>100000 || gcd(u,v)!=1)continue;
            for(I A:{u*u-v*v,2*u*v})
                if(!binary_search(rows.begin(),rows.end(),make_pair(A,B)))rest.emplace_back(A,B);
        }
        assert(rest.size()+rows.size()==31838);
        rows.swap(rest);
    }
    vector<vector<Eight>> data(rows.size());
    #pragma omp parallel for schedule(dynamic) num_threads(24)
    for(int i=0;i<int(rows.size());i++){
        ExtraRow row(rows[i].first,rows[i].second);
        row.all();data[i]=move(row.output);
    }
    int c=0;
    for(size_t i=0;i<rows.size();i++){
        assert(!data[i].empty());
        for(auto a:data[i]){
            cout<<rows[i].first<<" "<<rows[i].second;
            for(auto k:a)cout<<" "<<decimal(k);
            cout<<"\n";++c;
        }
    }
    cerr<<"previous labels "<<rows.size()<<" flat allocations "<<c<<" elapsed "<<omp_get_wtime()-t<<"\n";
}
