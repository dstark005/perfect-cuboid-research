// Independent reconstruction of the flat-class allocations, no original
// scanner headers, no old rank data.  Positive magnitudes of the raw forms.
// Compile with assertions on. Compare sorted output to the two input files.
#include <algorithm>
#include <array>
#include <cassert>
#include <bitset>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
#include <omp.h>
using namespace std;
using I=int64_t;
using W=__int128;
using Out=array<W,8>;
using Mask=bitset<256>;
using A8=array<I,8>;

vector<I> factors(I n,bool odd){
    vector<I> res;
    for(I i=2;i*i<=n;++i)if(n%i==0){
        int k=0;
        do{n/=i;++k;}while(n%i==0);
        if(!odd||k%2)res.push_back(i);
    }
    if(n>1)res.push_back(n);
    return res;
}
string str(W w){
    if(w<0)return "-"+str(-w);
    if(w==0)return "0";
    string s;
    while(w){s+=char('0'+w%10);w/=10;}
    return string(s.rbegin(),s.rend());
}

struct Prime {
    int p;
    vector<int> ns;
    vector<Mask> line;
    Prime(int l):p(l),ns(l,1),line(l){
        for(int i=1;i<p;i++)ns[i*i%p]=0;
        ns[0]=-1;
        // Sweep all possible character patterns for the four forms and
        // their rotated magnitudes. Intersection is projective, including
        // a point with zero first coordinate.
        for(int a=0;a<p;a++)for(int v=0;v<=p;v++){
            int x=v==p?0:1,y=v==p?1:v;
            int u=y-a*x,w=x+a*y;
            int vals[]={x,y,x+y,x-y,u,w,w-u,w+u};
            int mask=0,free=0;
            for(int j=0;j<8;j++){
                int z=ns[(vals[j]%p+p)%p];
                if(z==-1)free+=1<<j;
                else mask+=z<<j;
            }
            int j=0;
            do{
                line[a][mask+j]=true;
                line[a][255-(mask+j)]=true;
                j=(j-free)&free;
            }while(j);
        }
    }
};
vector<Prime> fields;

struct Cut{
    const Prime* field;
    Mask allowed;
};

vector<int> patterns(bool odd){
    // Enumerate dyadic valuation parities from primitive residues mod 8.
    bitset<16> possible;
    for(int x=0;x<8;x++)for(int y=0;y<8;y++)if((x|y)&1){
        int vals[]={x,y,x+y,x-y};
        for(int j=0;j<16;j++){
            if((__builtin_popcount(unsigned(j))%2==0)!=odd)continue;
            bool ok=true;
            for(int h=0;h<4;h++){
                int v=vals[h]&7;
                if(v!=0 && ((j>>h)&1)!=(v==2||v==6))ok=false;
            }
            if(ok)possible[j]=true;
        }
    }
    vector<int> r;
    for(int j=0;j<16;j++)if(possible[j])r.push_back(j);
    return r;
}

vector<Out> calculate(I a,I b){
    I M=a*a+b*b;
    vector<I> ps=factors(a*b,true);
    bool odd=ps.empty()||ps[0]!=2;
    if(!odd)ps.erase(ps.begin());
    static const auto oddP=patterns(true),evenP=patterns(false);
    const auto &pat=odd?oddP:evenP;
    vector<I> es{1};
    for(I l:factors(M,false)){
        int z=es.size();
        for(int j=0;j<z;j++)es.push_back(es[j]*l);
    }
    vector<Cut> cuts;
    for(auto &P:fields){
        int p=P.p;
        if(b%p==0 || M%p==0 || find(ps.begin(),ps.end(),p)!=ps.end())continue;
        int A=a%p,B=b%p;
        int r=0;
        while((r*B)%p!=A)r++;
        const Mask& base=P.line[r];
        if(base.all())continue;
        Mask c=base;
        if(P.ns[B])for(int j=0;j<256;j++)c[j]=base[j^240];
        cuts.push_back({&P,c});
    }
    vector<Out> output;
    // Encode each odd prime's position by two bits. The sum/difference
    // and coordinate positions switch partners only at primes of a.
    for(unsigned pos=0;pos<(1u<<(2*ps.size()));pos++){
        A8 c{1,1,1,1,1,1,1,1};
        for(size_t j=0;j<ps.size();j++){
            int k=(pos>>(2*j))&3;
            c[k]*=ps[j];
            c[4+(k^(b%ps[j]!=0))]*=ps[j];
        }
        for(int f:pat)for(int g:pat){
            bool both=f==12;
            if((a&1) && both==(g==12))continue;
            A8 v=c;
            for(int j=0;j<8;j++)if(((f+16*g)>>j)&1)v[j]*=2;
            for(I e:es){
                if((a&1) && both!=(e%2==0))continue;
                bool pass=true;
                for(auto &test:cuts){
                    auto &P=*test.field;
                    int m=P.ns[e%P.p]*240;
                    for(int i=0;i<8;i++)m^=P.ns[v[i]%P.p]<<i;
                    if(!test.allowed[m]){pass=false;break;}
                }
                if(pass)output.push_back({v[0],v[1],v[2],v[3],-W(e)*v[4],W(e)*v[5],W(e)*v[6],-W(e)*v[7]});
            }
        }
    }
    return output;
}

int main(){
    double start=omp_get_wtime();
    for(int p=3;p<=997;p+=2)if(factors(p,false)==vector<I>{p})fields.emplace_back(p);
    assert(fields.size()==167);
    vector<pair<I,I>> pairs;
    for(I u=1;u<=316;u++)for(I v=1;v<u;v++)if(u*u+v*v<=100000 && gcd(u,v)==1 && (u+v)%2){
        pairs.emplace_back(u*u-v*v,u*u+v*v);
        pairs.emplace_back(2*u*v,u*u+v*v);
    }
    assert(pairs.size()==31838);
    vector<vector<Out>> result(pairs.size());
    #pragma omp parallel for num_threads(26) schedule(dynamic)
    for(int i=0;i<int(pairs.size());i++)result[i]=calculate(pairs[i].first,pairs[i].second);
    int count=0;
    for(size_t i=0;i<pairs.size();i++)for(auto &row:result[i]){
        cout<<pairs[i].first<<" "<<pairs[i].second;
        for(W x:row)cout<<" "<<str(x);
        cout<<"\n";count++;
    }
    cerr<<"raw allocation audit labels "<<pairs.size()<<" assignments "<<count<<" wall "<<omp_get_wtime()-start<<"\n";
}
