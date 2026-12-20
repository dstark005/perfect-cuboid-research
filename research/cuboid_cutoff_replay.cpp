// Original exact common-content test on the sparse output of the linear pass.
#define main archived_cosine_driver
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#include "cuboid_cosine_direct.cpp"
#pragma GCC diagnostic pop
#undef main

int main(int argc,char** argv){
    assert(argc==3);
    int high=stoi(argv[1]),workers=stoi(argv[2]);
    assert(high>=100000 && high<=100000000 && workers>0);
    double start=omp_get_wtime();
    init(max(1000000,2*high));
    controls();
    vector<array<I,3>> input;
    I a,b,m;
    while(cin>>a>>b>>m){
        assert(0<a && a<b && b<=high && gcd(a,b)==1 && m>2 && a*b%m==0);
        input.push_back({a,b,m});
    }
    assert(cin.eof());
    I kept=0;
    #pragma omp parallel for num_threads(workers) schedule(dynamic) reduction(+:kept)
    for(size_t j=0;j<input.size();j++){
        auto [A,B,k]=input[j];
        Row r(A,B);
        assert(r.flat!=k && r.preliminary(k));
        if(!r.apply(k))continue;
        kept++;
        #pragma omp critical
        cout<<A<<" "<<B<<" "<<k<<"\n"<<flush;
    }
    cerr<<"common e through "<<high<<" workers "<<workers<<" rows "<<input.size()
        <<" survivors "<<kept<<" wall "<<omp_get_wtime()-start<<"\n";
}
