// Independent scalar transcription of historical source semantics for fixtures.
// This is not a native MSVC STL test. See native_msvc_probe.cpp for that.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
constexpr int N=83; constexpr int64_t M=2147483647;
struct PM {int64_t state; explicit PM(uint64_t seed,bool warm,bool halve):state(halve && seed>=M ? seed/2:seed){if(warm)next();} double next(){int64_t hi=state/127773,lo=state-hi*127773;state=16807*lo-2836*hi;if(state<=0)state+=M;return state*4.656612875e-10;}};
struct MS {uint32_t state; explicit MS(uint32_t seed):state(seed){} unsigned next(){state=214013u*state+2531011u;return (state>>16)&32767;}};
vector<int> make(string f,uint32_t seed){vector<int>b(N);iota(b.begin(),b.end(),0);
 if(f.rfind("poro",0)==0){bool draw=f=="poro_global_draw_remove",round=f=="poro_round_legacy";PM p(seed,!draw&&!round,!round);if(draw){vector<int> result;while(!b.empty()){int j=min(int(b.size()*p.next()),int(b.size())-1);result.push_back(b[j]);b[j]=b.back();b.pop_back();}b=result;}else for(int i=N-1;i>=0;--i){double u=p.next();int j=round?int(i*u+.5):int((i+1)*u);j=min(j,i);swap(b[i],b[j]);}}
 else {MS p(seed);int passes=(f=="msvc2"||f=="msvc2_inverse"||f=="msvc_reject2")?2:1;bool reject=f.rfind("msvc_reject",0)==0;for(int pass=0;pass<passes;++pass)for(int i=1;i<N;++i){unsigned x=p.next();if(reject){unsigned limit=32768-32768%(i+1);while(x>=limit)x=p.next();}swap(b[i],b[x%(i+1)]);}}
 if(f.find("_inverse")!=string::npos){vector<int>inv(N);for(int i=0;i<N;++i)inv[b[i]]=i;return inv;}if(f.find("_reseed_twice")!=string::npos){vector<int> out(N);for(int i=0;i<N;++i)out[i]=b[b[i]];return out;}return b;}
int main(int argc,char** argv){if(argc!=3)return 1;auto b=make(argv[1],stoull(argv[2]));for(int i=0;i<N;++i)cout<<(i?",":"")<<b[i];cout<<"\n";}
