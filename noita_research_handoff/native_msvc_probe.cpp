// Compile with the actual VC9 or VC12 cl.exe (native, not /clr).
// Captures std::random_shuffle behavior independently of assumed emulation.
#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <vector>
int main(){const unsigned seeds[]={0,1,12,42,83,1234567,1603065600u,2147483648u};
 for(size_t k=0;k<sizeof(seeds)/sizeof(seeds[0]);++k){std::vector<int> a;for(int i=0;i<83;++i)a.push_back(i);std::srand(seeds[k]);
 for(int p=1;p<=2;++p){std::random_shuffle(a.begin(),a.end());std::cout<<seeds[k]<<" "<<p;for(size_t i=0;i<a.size();++i)std::cout<<" "<<a[i];std::cout<<"\n";}}}
