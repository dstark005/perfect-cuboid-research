// Differential test of Row::apply, without scanning a denominator interval.
// The control path uses explicit projective lines and no binary elimination.
// Both paths use the archived match() at primes not dividing m.
#define main linear_archived_main
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#include "cuboid_cutoff_linear.cpp"
#pragma GCC diagnostic pop
#undef main
#include <random>

static I attempts=0, lines=0;

bool direct_block(Four v, int p) {
    int pos=-1;
    for(int k=0;k<4;k++) if(v[k]%p==0) {assert(pos==-1);pos=k;}
    assert(pos>=0);
    int x[4]={0,1,-1,1}, y[4]={1,0,1,1};
    I s=x[pos], t=y[pos];
    Four field{s,t,s+t,s-t};
    int first=-1;
    for(int k=0;k<4;k++) if(k!=pos) {
        int value=signbitp(field[k],p)^signbitp(v[k],p);
        if(first<0)first=value;
        if(first!=value)return false;
    }
    return true;
}

bool brute(Row& r,I m) {
    vector<int> q=factors(m);
    if(q[0]==2)q.erase(q.begin());
    assert(!q.empty() && q.size()<=9);
    // For even numerator the two primitive dyadic placements are independent
    // in the filter. For odd numerator exactly one has two odd coordinates.
    for(I word=0;word<(I(1)<<(2*q.size()));word++){
        Four a{1,1,1,1}, b{-1,1,1,-1};
        I j=word;
        for(int p:q){
            int t=j%4;j/=4;
            a[t]*=p;
            int alt[4]={1,0,3,2};
            b[r.B%p==0?t:alt[t]]*=p;
        }
        for(int u=0;u<16;u++)for(int v=0;v<16;v++){
            auto valid=[&](int k){return m%2?(k==0||k==12):(k==1||k==2||k==4||k==8);};
            if(!valid(u)||!valid(v))continue;
            if((r.A&1) && int(u==12)+int(v==12)!=1)continue;
            Four l=a,w=b;attempts++;
            for(int k=0;k<4;k++){
                if(u&(1<<k))l[k]*=2;
                if(v&(1<<k))w[k]*=2;
            }
            bool ok=true;
            for(int p:q){
                if(!direct_block(l,p)||!direct_block(w,p)){ok=false;break;}
            }
            if(!ok)continue;
            lines++;
            w[0]*=-1;w[3]*=-1;
            if(r.match(m,l,w))return true;
        }
    }
    return false;
}

int main(){
    init(1000000);
    controls();
    int pass=0,fail=0;
    auto check=[&](I a,I b,I m){
        Row r(a,b);
        bool res=r.apply(m),control=brute(r,m);
        if(res!=control){cerr<<"disagree "<<a<<" "<<b<<" "<<m<<"\n";abort();}
        pass+=res;fail+=!res;
    };
    ifstream inp("cuboid_cutoff_linear_100m.txt");
    I a,b,m;int index=0;
    while(inp>>a>>b>>m){
        if(index++%83==0)check(a,b,m);
    }
    assert(index==16891 && pass==204 && !fail);
    ifstream last("cuboid_cutoff_replay_100m.txt");
    while(last>>a>>b>>m)check(a,b,m);
    assert(pass==212 && !fail);
    mt19937_64 gen(16001226);
    vector<int> odd{3,5,7,11,13,17,19,23,29,31,37,41,43,47};
    for(int i=0;i<1200;i++){
        shuffle(odd.begin(),odd.end(),gen);
        I A=(i%3==0?1:4),B=1,M=(i%3==1?2:1);
        for(int k=0;k<=i%5;k++){
            I q=odd[k];
            if(gen()&1)A*=q;else B*=q;
            M*=q;
        }
        while(B<=A)B*=53;
        assert(gcd(A,B)==1 && A*B%M==0 && B<=INT32_MAX);
        check(A,B,M);
    }
    cout<<"archived stratified positives 204, final eight positives 8, synthetic 1200\n"
        <<"total pass "<<pass<<" fail "<<fail<<" discrepancies 0\n"
        <<"direct placements tried "<<attempts<<" passing moving-prime lines "<<lines<<"\n";
}
