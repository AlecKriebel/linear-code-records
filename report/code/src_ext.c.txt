/* (t,t)-extension search: append t coordinates to a linear [n,k,d] code over GF(q) so that the minimum distance
 * grows by t.  A new coordinate is a linear functional f on the message space; the extended code has distance
 * d+t iff every codeword c of weight w(c) < d+t vanishes on at most w(c)-d of the t functionals.
 *
 * usage: ext matfile d T [maxF] [restarts] [seed]
 *   matfile: "q n k" + k rows of n tokens (same format as verify/mindist.c)
 * Output: weight counts, number of admissible functionals, and the longest chain found ("COL" lines, .mat tokens).
 * The result is NOT trusted: the extended matrix is re-verified from scratch by verify/mindist.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned char u8;
static int q, p, e, n, k;
static u8 addt[16][16], mult[16][16];
static int pw[16], lg[16];
static void build_field(void){
  int i,a,b;
  for(i=0;i<16;i++) lg[i]=-1;
  if(q==2||q==3||q==5||q==7){ p=q; e=1; for(a=0;a<q;a++)for(b=0;b<q;b++){ addt[a][b]=(a+b)%q; mult[a][b]=(a*b)%q; } return; }
  if(q==4){p=2;e=2;} else if(q==8){p=2;e=3;} else if(q==9){p=3;e=2;} else { fprintf(stderr,"bad q\n"); exit(2); }
  int red[3]={1,1,0};
  int cur[3]={1,0,0};
  for(i=0;i<q-1;i++){
    int code=0, mulp=1, j; for(j=0;j<e;j++){ code+=cur[j]*mulp; mulp*=p; }
    pw[i]=code;
    int top=cur[e-1], nx[3]={0,0,0};
    for(j=e-1;j>=1;j--) nx[j]=cur[j-1];
    nx[0]=0;
    for(j=0;j<e;j++) nx[j]=(nx[j]+top*red[j])%p;
    for(j=0;j<e;j++) cur[j]=nx[j];
  }
  for(i=0;i<q-1;i++) lg[pw[i]]=i;
  for(a=0;a<q;a++)for(b=0;b<q;b++){
    int j, code=0, mulp=1, va[3], vb[3], x=a, y=b;
    for(j=0;j<e;j++){ va[j]=x%p; x/=p; vb[j]=y%p; y/=p; }
    for(j=0;j<e;j++){ code+=((va[j]+vb[j])%p)*mulp; mulp*=p; }
    addt[a][b]=code;
    mult[a][b]=(a==0||b==0)?0:pw[(lg[a]+lg[b])%(q-1)];
  }
}
#define KMAX 24
static u8 G[64][512];
static u8 RM[64][16][512];
static u8 st[65][512];
static u8 msg[64];
static int D, T, wmax;
typedef struct { u8 u[KMAX]; u8 j; } Pt;
static Pt *S; static size_t nS, capS;
static unsigned long long hist[1024];
static void add_pt(int w){
  if(nS==capS){ capS=capS?capS*2:(1<<16); S=realloc(S,capS*sizeof(Pt)); if(!S){fprintf(stderr,"oom\n");exit(3);} }
  memcpy(S[nS].u,msg,k); S[nS].j=(u8)(w>=D?w-D:0); nS++;
}
static void rec(int pos){
  int c,x;
  if(pos==k-1){
    const u8*a=st[pos];
    for(c=0;c<q;c++){ const u8*b=RM[pos][c]; int w=0;
      for(x=0;x<n;x++) w+=(addt[a[x]][b[x]]!=0);
      hist[w]++; if(w<=wmax){ msg[pos]=c; add_pt(w); } }
    return;
  }
  for(c=0;c<q;c++){ const u8*a=st[pos]; const u8*b=RM[pos][c]; u8*o=st[pos+1]; msg[pos]=c; for(x=0;x<n;x++) o[x]=addt[a[x]][b[x]]; rec(pos+1); }
}
static uint64_t rs=88172645463325252ULL;
static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline int ip(const u8*f,const u8*u){ int acc=0,i; for(i=0;i<k;i++) acc=addt[acc][mult[f[i]][u[i]]]; return acc; }

static int *slack; static u8 (*gF)[KMAX]; static size_t gnF, gn0; static size_t *order, *sat, *act; static size_t *undo[40];
static int bestt=0; static u8 bestcols[40][KMAX], curcols[40][KMAX]; static long nodes=0, node_budget=0; static int small=0;
typedef struct { double c; size_t i; } Cand;
static int cmpc(const void*a,const void*b){ double x=((const Cand*)a)->c, y=((const Cand*)b)->c; return x<y?-1:(x>y?1:0); }
static void dfs(int step, size_t start){
  if(step>bestt){ bestt=step; memcpy(bestcols,curcols,sizeof curcols); }
  if(step==T || nodes>=node_budget) return;
  nodes++;
  int rem=T-step; size_t ns=0, na=0;
  for(size_t a=gn0;a<nS;a++){ if(slack[a]==0) sat[ns++]=a; else if(slack[a]<rem) act[na++]=a; }
  /* local copies: sat/act are reused by deeper levels */
  size_t *lsat=malloc((ns+1)*sizeof(size_t)), *lact=malloc((na+1)*sizeof(size_t));
  memcpy(lsat,sat,ns*sizeof(size_t)); memcpy(lact,act,na*sizeof(size_t));
  size_t cap = small ? gnF : 400; Cand *cd=malloc((cap+1)*sizeof(Cand)); size_t nc=0;
  if(small){
    for(size_t a=start;a<gnF;a++){ const u8*g=gF[a]; int ok=1; for(size_t b=0;b<ns;b++) if(ip(g,S[lsat[b]].u)==0){ ok=0; break; } if(ok){ cd[nc].i=a; nc++; } }
  } else {
    for(size_t a=gnF-1;a>0;a--){ size_t b=rnd()%(a+1); size_t tmp=order[a]; order[a]=order[b]; order[b]=tmp; }
    for(size_t a=0;a<gnF && nc<cap;a++){ const u8*g=gF[order[a]]; int ok=1; for(size_t b=0;b<ns;b++) if(ip(g,S[lsat[b]].u)==0){ ok=0; break; } if(ok){ cd[nc].i=order[a]; nc++; } }
  }
  for(size_t ci=0;ci<nc;ci++){ const u8*g=gF[cd[ci].i]; double cost=0;
    for(size_t b=0;b<na;b++){ size_t a=lact[b]; if(ip(g,S[a].u)==0) cost += (slack[a]==1)?1.0:((slack[a]==2)?0.12:0.015); }
    cd[ci].c=cost+1e-6*(double)(rnd()%1000); }
  qsort(cd,nc,sizeof(Cand),cmpc);
  size_t lim = small ? nc : (nc<4?nc:4);
  for(size_t ci=0;ci<lim && bestt<T && nodes<node_budget;ci++){
    const u8*g=gF[cd[ci].i]; size_t nu=0;
    for(size_t a=gn0;a<nS;a++) if(slack[a]>0 && ip(g,S[a].u)==0){ slack[a]--; undo[step][nu++]=a; }
    memcpy(curcols[step],g,KMAX);
    dfs(step+1, small?cd[ci].i:0);
    for(size_t b=0;b<nu;b++) slack[undo[step][b]]++;
  }
  free(cd); free(lsat); free(lact);
}
int main(int argc,char**argv){
  int i,j,c,x;
  if(argc<4){ fprintf(stderr,"usage: ext matfile d T [maxF] [restarts] [seed]\n"); return 2; }
  FILE*fp=fopen(argv[1],"r"); if(!fp){perror("mat");return 2;}
  D=atoi(argv[2]); T=atoi(argv[3]);
  size_t maxF=argc>4?(size_t)atol(argv[4]):200000; int restarts=argc>5?atoi(argv[5]):30;
  if(argc>6) rs^=(uint64_t)atol(argv[6])*0x9E3779B97F4A7C15ULL;
  if(fscanf(fp,"%d %d %d",&q,&n,&k)!=3) return 2;
  if(k>KMAX){ fprintf(stderr,"k too large\n"); return 2; }
  build_field();
  for(i=0;i<k;i++) for(j=0;j<n;j++){ int t; if(fscanf(fp,"%d",&t)!=1){ fprintf(stderr,"short input\n"); return 2; }
    if(e==1) G[i][j]=t; else G[i][j]=(t<0)?0:pw[t]; }
  fclose(fp);
  wmax=D+T-1;
  for(i=0;i<k;i++) for(c=0;c<q;c++) for(x=0;x<n;x++) RM[i][c][x]=mult[c][G[i][x]];
  for(int lead=0;lead<k;lead++){
    memset(msg,0,sizeof msg); msg[lead]=1;
    memcpy(st[lead+1],RM[lead][1],512);
    if(lead==k-1){ int w=0; for(x=0;x<n;x++) w+=(st[k][x]!=0); hist[w]++; if(w<=wmax) add_pt(w); }
    else rec(lead+1);
  }
  int dmin=-1; for(i=0;i<=n;i++) if(hist[i]){ dmin=i; break; }
  printf("MIN %d (expected %d) points:", dmin, D);
  for(j=0;j<T;j++) printf(" w%d=%llu", D+j, hist[D+j]);
  printf("\n");
  if(dmin!=D){ printf("DMISMATCH\n"); return 1; }
  /* group points by level */
  size_t *lvl_start=calloc(T+2,sizeof(size_t)); Pt *SS=malloc((nS+1)*sizeof(Pt));
  { size_t cnt[64]={0}; for(size_t a=0;a<nS;a++) cnt[S[a].j]++; size_t acc=0; for(j=0;j<T;j++){ lvl_start[j]=acc; acc+=cnt[j]; } lvl_start[T]=acc;
    size_t pos[64]; for(j=0;j<T;j++) pos[j]=lvl_start[j]; for(size_t a=0;a<nS;a++) SS[pos[S[a].j]++]=S[a]; }
  free(S); S=SS;
  size_t n0=lvl_start[1];
  /* admissible functionals: nonzero on every minimum-weight point */
  double total=1; for(i=0;i<k;i++) total*=q; total=(total-1)/(q-1);
  u8 (*F)[KMAX]=malloc(maxF*KMAX); size_t nF=0; unsigned long long good=0, tested=0;
  int full = total<=6e7;
  unsigned long long tries = full ? (unsigned long long)total : 300000000ULL;
  u8 f[KMAX];
  if(full){
    for(int lead=0;lead<k;lead++){
      unsigned long long cntl=1; for(i=lead+1;i<k;i++) cntl*=q;
      for(unsigned long long v=0;v<cntl;v++){
        unsigned long long y=v; memset(f,0,KMAX); f[lead]=1; for(i=k-1;i>lead;i--){ f[i]=y%q; y/=q; }
        tested++; int ok=1; for(size_t a=0;a<n0;a++) if(ip(f,S[a].u)==0){ ok=0; break; }
        if(!ok) continue;
        good++;
        if(nF<maxF){ memcpy(F[nF++],f,KMAX); } else { uint64_t r=rnd()%good; if(r<maxF) memcpy(F[r],f,KMAX); }
      }
    }
  } else {
    while(tested<tries && nF<maxF){
      int nz=0; memset(f,0,KMAX); for(i=0;i<k;i++){ f[i]=rnd()%q; nz|=f[i]; } if(!nz) continue;
      tested++; int ok=1; for(size_t a=0;a<n0;a++) if(ip(f,S[a].u)==0){ ok=0; break; }
      if(!ok) continue;
      good++; memcpy(F[nF++],f,KMAX);
    }
  }
  printf("FUNCTIONALS good=%llu tested=%llu total=%.0f %s kept=%zu\n", good, tested, total, full?"(exhaustive)":"(sampled)", nF);
  if(nF==0){ printf("CHAIN t=0\n"); return 0; }
  /* chain search: depth-first with cost ordering (exhaustive when few functionals are admissible) */
  slack=malloc(nS*sizeof(int)); for(size_t a2=0;a2<nS;a2++) slack[a2]=S[a2].j;
  gF=F; gnF=nF; gn0=n0;
  order=malloc(nF*sizeof(size_t)); for(size_t a2=0;a2<nF;a2++) order[a2]=a2;
  for(i=0;i<=T;i++){ undo[i]=malloc(nS*sizeof(size_t)); }
  sat=malloc(nS*sizeof(size_t)); act=malloc(nS*sizeof(size_t));
  small = nF<=4000;
  node_budget = small ? 400000 : (long)restarts*10;
  dfs(0,0);
  printf("SEARCH nodes=%ld %s\n", nodes, small?"(ordered exhaustive within budget)":"(beam)");
  printf("CHAIN t=%d\n", bestt);
  for(i=0;i<bestt;i++){ printf("COL %d", i+1); for(j=0;j<k;j++){ int v=bestcols[i][j]; printf(" %d", e==1? v : (v==0?-1:lg[v])); } printf("\n"); }
  return 0;
}
