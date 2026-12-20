// Enumerate opposite leg and face pairs with the same body diagonal.
// Compile with g++ -std=c++17 -O3 cuboid_body_scan.cpp -o cuboid_body_scan
// This is a finite prefix check. No floating point arithmetic is used.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

using u32 = std::uint32_t;
using u64 = std::uint64_t;
struct Pair { u32 even, odd; };
static u64 sq(u32 x) { return u64(x)*x; }

static void require(bool truth) {
    if (!truth) throw std::runtime_error("audit or input check failed");
}

static bool leg_pair(const Pair* a, size_t count, u32 c, u32& y, u32& z) {
    size_t i=0, j=count;
    const u64 target=sq(c);
    while (i+1<j) {
        const u64 sum=sq(a[i].even)+sq(a[j-1].even);
        if (sum<target) ++i;
        else if (sum>target) --j;
        else { y=a[i].even; z=a[j-1].even; return true; }
    }
    return false;
}

int main(int argc, char** argv) {
    require(argc==2);
    const u64 cap=std::stoull(argv[1]);
    require(1<=cap && cap<=2147483647ULL);
    // Test a positive join and a negative join on a known 7-24-25 multiple.
    const Pair unit[]={{4,3},{28,45},{96,47},{112,15}};
    u32 y=0,z=0;
    require(leg_pair(unit,4,100,y,z) && y==28 && z==96);
    require(!leg_pair(unit,4,101,y,z));

    // For a primitive box every prime dividing D is 1 mod 4. A 3 mod 4
    // prime would divide both legs of all three right triangles. Even D
    // is impossible by the body equation mod 4. The multiplier k|D
    // has the same restriction. allowed[t] corresponds to k=4*t+1.
    const size_t slots=(cap-1)/4+1;
    std::vector<bool> allowed(slots,true);
    // All odd divisors congruent to 3 mod 4 suffice, primality is unnecessary.
    for (u64 f=3; f*f<=cap; f+=4)
        for (u64 m=3*f; m<=cap; m+=4*f) allowed[m/4]=false;
    // Any forbidden k=1 mod 4 has at least two 3 mod 4 prime factors,
    // including multiplicities, so the smaller is at most sqrt(k).
    std::vector<u32> ks;
    for (size_t t=0;t<slots;++t) if (allowed[t]) ks.push_back(4*t+1);
    std::vector<size_t> offset(slots+1);
    auto generate=[&](auto emit) {
        for (u32 m=2; sq(m)<cap; ++m)
            for (u32 n=1+(m%2); n<m && sq(m)+sq(n)<=cap; n+=2) {
                if (std::gcd(m,n)!=1) continue;
                const u64 d=sq(m)+sq(n);
                const u32 a=2*m*n, b=sq(m)-sq(n);
                const u32 limit=cap/d;
                for (u32 k : ks) {
                    if (k>limit) break;
                    emit(size_t(k*d/4), Pair{k*a,k*b});
                }
            }
    };
    generate([&](size_t t,Pair){++offset[t];});
    std::partial_sum(offset.begin(),offset.end(),offset.begin());
    std::vector<Pair> data(offset.back());
    // Counting down converts cumulative ends to starts, preserving the sentinel.
    generate([&](size_t t,Pair p){data[--offset[t]]=p;});
    size_t groups=0, targets=0, direct=0;
    for (size_t t=0;t<slots;++t) {
        const u32 D=4*t+1;
        const auto lo=offset[t], hi=offset[t+1];
        if (lo==hi) {
            require(!allowed[t] || D==1);
            continue;
        }
        require(allowed[t]);
        ++groups;
        std::sort(data.begin()+lo,data.begin()+hi,[](Pair a, Pair b){return a.even<b.even;});
        for (size_t i=lo;i<hi;++i) {
            require(sq(data[i].even)+sq(data[i].odd)==sq(D));
            require(i==lo || data[i-1].even<data[i].even);
        }
        // Independent enumeration of all legs for the small admissible D.
        if (D<=10000) {
            size_t j=lo;
            u32 odd=D;
            for (u32 even=2;even<D;even+=2) {
                while (odd>=2 && sq(odd)+sq(even)>sq(D)) odd-=2;
                if (sq(odd)+sq(even)==sq(D)) {
                    require(j<hi && data[j].odd==odd && data[j].even==even);
                    ++j;
                }
            }
            require(j==hi);
            ++direct;
        }
        if (hi-lo<3) continue;
        for (size_t i=lo;i<hi;++i) {
            const auto [c,x]=data[i];
            ++targets;
            if (!leg_pair(data.data()+lo,hi-lo,c,y,z)) continue;
            auto opposite=[&](u32 e) {
                auto k=std::lower_bound(data.begin()+lo,data.begin()+hi,e,
                    [](Pair p,u32 v){return p.even<v;});
                require(k!=data.begin()+hi && k->even==e);
                return k->odd;
            };
            const u32 a=opposite(z), b=opposite(y);
            require(sq(x)+sq(y)==sq(a) && sq(x)+sq(z)==sq(b) &&
                    sq(y)+sq(z)==sq(c) && sq(x)+sq(c)==sq(D));
            std::cout<<"witness x y z a b c D "<<x<<" "<<y<<" "<<z<<" "<<a<<" "<<b<<" "<<c<<" "<<D<<"\n";
            return 0;
        }
    }
    std::cout<<"inclusive D cap "<<cap<<"\nnonempty admissible groups "<<groups
             <<"\nPythagorean pairs "<<data.size()<<"\nsmall groups cross-checked "<<direct
             <<"\nface targets with at least three pairs "<<targets
             <<"\nno perfect cuboid through this cap\n";
}
