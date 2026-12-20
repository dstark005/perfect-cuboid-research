// Feed the archived finite-prime code the exact residue signature of the
// large family. This is not a run of the fixed-width numerator enumerator.
// The moving-prime tests outside this signature are proved in the note.
#define main archived_main
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#ifdef LINEAR
#include "cuboid_cutoff_linear.cpp"
#else
#include "cuboid_cosine_direct.cpp"
#endif
#pragma GCC diagnostic pop
#undef main
int main(){
    init(1000000);
    // A is even, 3 and 7 divide A. No other prime occurs in m.
    // All tested primes divide A, B is a square unit and M is a unit.
    Row r(84,1);
    r.pr.clear();
    for(const auto& f:tests)r.pr.push_back({&f,0,0});
    r.M=1;
    Four l{1,1,2,42},w{1,1,42,2};
#ifdef LINEAR
    r.next=tests.size();
    assert(r.match(21,l,w));
    cout<<"binary elimination";
#else
    r.es={1};
    assert(r.match(21,l,w,1));
    cout<<"common content";
#endif
    assert(r.preliminary(21) && r.apply(21));
    cout<<" m=21, normalized prime tables "<<r.pr.size()<<" match=1 apply=1\n";
}
