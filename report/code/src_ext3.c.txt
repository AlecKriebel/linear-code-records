/* built from ext.c: same field construction, different search */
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

/* ext3: (3,3)-extension search that looks at EVERY linear functional, using a meet-in-the-middle evaluation.
 *
 * A code [n,k,D] is extended by three coordinates f1,f2,f3 (linear functionals of the message) to [n+3,k,D+3] iff
 *   every codeword of weight D   is nonzero under all three,
 *   every codeword of weight D+1 is zero under at most one of them,
 *   every codeword of weight D+2 is zero under at most two of them.
 * Writing f = (fA,fB) on the two halves of the message, <f,u> = <fA,uA> + <fB,uB>, so the value of every functional on
 * every light codeword is a comparison of one row of table TA with one row of table TB.  The functionals with the fewest
 * zeros on the weight-(D+1) words are kept, and triples with pairwise disjoint zero sets there are searched.
 *
 * usage: ext3 matfile D [keep] [maxsec] [threads]
 * Output is in the format of ext ("COL" lines, "CHAIN t=3" or "CHAIN t=0").  The result is NOT trusted: the extended
 * matrix is re-verified from scratch by verify/mindist.
 */
#include <time.h>
#include <omp.h>
#define KMAX 24
static u8 G[64][512];
static u8 RM[64][16][512];
static u8 st[65][512];
static u8 msg[64];
static int D, wmax;
typedef struct { u8 u[KMAX]; u8 j; } Pt;
static Pt *S; static size_t nS, capS;
static unsigned long long hist[1024];
static void add_pt(int w){
  if(nS==capS){ capS=capS?capS*2:(1<<16); S=realloc(S,capS*sizeof(Pt)); if(!S){fprintf(stderr,"oom\n");exit(3);} }
  memcpy(S[nS].u,msg,k); S[nS].j=(u8)(w-D); nS++;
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
static double now(void){ struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return t.tv_sec+1e-9*t.tv_nsec; }
typedef struct { uint32_t a, b; uint32_t cnt; } Fn;
static int cmpfn(const void*x,const void*y){ uint32_t a=((const Fn*)x)->cnt, b=((const Fn*)y)->cnt; return a<b?-1:(a>b?1:0); }

int main(int argc,char**argv){
  int i,j,c,x;
  if(argc<3){ fprintf(stderr,"usage: ext3 matfile D [keep] [maxsec] [threads]\n"); return 2; }
  FILE*fp=fopen(argv[1],"r"); if(!fp){perror("mat");return 2;}
  D=atoi(argv[2]);
  size_t KEEP=argc>3?(size_t)atol(argv[3]):400000; double maxsec=argc>4?atof(argv[4]):600; int nth=argc>5?atoi(argv[5]):2;
  if(fscanf(fp,"%d %d %d",&q,&n,&k)!=3) return 2;
  if(k>KMAX||k<4){ fprintf(stderr,"k out of range\n"); return 2; }
  build_field();
  for(i=0;i<k;i++) for(j=0;j<n;j++){ int t; if(fscanf(fp,"%d",&t)!=1){ fprintf(stderr,"short input\n"); return 2; }
    if(e==1) G[i][j]=t; else G[i][j]=(t<0)?0:pw[t]; }
  fclose(fp);
  double t0=now();
  wmax=D+2;
  for(i=0;i<k;i++) for(c=0;c<q;c++) for(x=0;x<n;x++) RM[i][c][x]=mult[c][G[i][x]];
  for(int lead=0;lead<k;lead++){
    memset(msg,0,sizeof msg); msg[lead]=1;
    memcpy(st[lead+1],RM[lead][1],512);
    if(lead==k-1){ int w=0; for(x=0;x<n;x++) w+=(st[k][x]!=0); hist[w]++; if(w<=wmax) add_pt(w); }
    else rec(lead+1);
  }
  int dmin=-1; for(i=0;i<=n;i++) if(hist[i]){ dmin=i; break; }
  printf("MIN %d (expected %d) points: w%d=%llu w%d=%llu w%d=%llu  (%.0fs)\n", dmin, D, D, hist[D], D+1, hist[D+1], D+2, hist[D+2], now()-t0);
  if(dmin!=D){ printf("DMISMATCH\n"); return 1; }
  /* order the points by level */
  size_t nl[3]={0,0,0}; for(size_t a=0;a<nS;a++) nl[S[a].j]++;
  size_t off[4]; off[0]=0; off[1]=nl[0]; off[2]=nl[0]+nl[1]; off[3]=nS;
  Pt*SS=malloc((nS+1)*sizeof(Pt)); { size_t pos[3]={off[0],off[1],off[2]}; for(size_t a=0;a<nS;a++) SS[pos[S[a].j]++]=S[a]; } free(S); S=SS;
  size_t n0=nl[0], n1=nl[1], n2=nl[2];
  /* the two tables */
  int ka=k/2, kb=k-ka; size_t NA=1, NB=1; for(i=0;i<ka;i++) NA*=q; for(i=0;i<kb;i++) NB*=q;
  size_t R=(nS+63)&~(size_t)63;
  if((double)(NA+NB)*R>4.5e9){ fprintf(stderr,"tables too large\n"); printf("CHAIN t=0\n"); return 0; }
  u8*TA=aligned_alloc(64,NA*R), *TB=aligned_alloc(64,NB*R); if(!TA||!TB){ fprintf(stderr,"oom\n"); return 3; }
  u8 neg[16]; for(c=0;c<q;c++) for(x=0;x<q;x++) if(addt[c][x]==0) neg[c]=x;
  #pragma omp parallel for num_threads(nth) schedule(static)
  for(size_t a=0;a<NA;a++){ u8 f[KMAX]; size_t y=a; for(int ii=0;ii<ka;ii++){ f[ii]=y%q; y/=q; }
    u8*row=TA+a*R; for(size_t p=0;p<nS;p++){ int acc=0; for(int ii=0;ii<ka;ii++) acc=addt[acc][mult[f[ii]][S[p].u[ii]]]; row[p]=acc; }
    for(size_t p=nS;p<R;p++) row[p]=0xFE; }
  #pragma omp parallel for num_threads(nth) schedule(static)
  for(size_t b=0;b<NB;b++){ u8 f[KMAX]; size_t y=b; for(int ii=0;ii<kb;ii++){ f[ii]=y%q; y/=q; }
    u8*row=TB+b*R; for(size_t p=0;p<nS;p++){ int acc=0; for(int ii=0;ii<kb;ii++) acc=addt[acc][mult[f[ii]][S[p].u[ka+ii]]]; row[p]=neg[acc]; }
    for(size_t p=nS;p<R;p++) row[p]=0xFF; }
  /* normalised first halves: zero, or first nonzero digit equal to 1 */
  u8*normA=calloc(NA,1), *normB=calloc(NB,1);
  for(size_t a=1;a<NA;a++){ size_t y=a; while(y%q==0) y/=q; normA[a]=(y%q==1); }
  for(size_t b=1;b<NB;b++){ size_t y=b; while(y%q==0) y/=q; normB[b]=(y%q==1); }
  printf("TABLES NA=%zu NB=%zu row=%zu  (%.0fs)\n", NA, NB, R, now()-t0); fflush(stdout);
  /* pass 1: histogram of the number of zeros on level 1 among admissible functionals */
  unsigned long long *H=calloc(n1+2,sizeof(unsigned long long)); unsigned long long good=0, tested=0;
  #pragma omp parallel num_threads(nth)
  { unsigned long long *h=calloc(n1+2,sizeof(unsigned long long)); unsigned long long g=0, te=0;
    #pragma omp for schedule(dynamic,16)
    for(size_t a=0;a<NA;a++){ if(a && !normA[a]) continue; const u8*ta=TA+a*R;
      for(size_t b=0;b<NB;b++){ if(!a && !normB[b]) continue; const u8*tb=TB+b*R; te++;
        int bad=0; for(size_t p=0;p<n0;p++) bad|=(ta[p]==tb[p]); if(bad) continue;
        unsigned cnt=0; for(size_t p=n0;p<n0+n1;p++) cnt+=(ta[p]==tb[p]);
        h[cnt]++; g++; } }
    #pragma omp critical
    { for(size_t s=0;s<=n1;s++) H[s]+=h[s]; good+=g; tested+=te; }
    free(h); }
  size_t thr=0; { unsigned long long acc=0; for(size_t s=0;s<=n1;s++){ if(acc+H[s]>KEEP) break; acc+=H[s]; thr=s; } }
  { size_t lo=0; while(lo<=n1 && !H[lo]) lo++; unsigned long long acc=0; for(size_t s=0;s<=thr;s++) acc+=H[s];
    printf("FUNCTIONALS good=%llu tested=%llu (exhaustive) fewest level-1 zeros=%zu, keeping %llu with at most %zu  (%.0fs)\n", good, tested, lo, acc, thr, now()-t0); fflush(stdout); }
  if(!good){ printf("CHAIN t=0\n"); return 0; }
  /* pass 2: collect them */
  Fn*F=malloc((KEEP+16)*sizeof(Fn)); size_t nF=0;
  #pragma omp parallel for num_threads(nth) schedule(dynamic,16)
  for(size_t a=0;a<NA;a++){ if(a && !normA[a]) continue; const u8*ta=TA+a*R;
    for(size_t b=0;b<NB;b++){ if(!a && !normB[b]) continue; const u8*tb=TB+b*R;
      int bad=0; for(size_t p=0;p<n0;p++) bad|=(ta[p]==tb[p]); if(bad) continue;
      unsigned cnt=0; for(size_t p=n0;p<n0+n1;p++) cnt+=(ta[p]==tb[p]);
      if(cnt<=thr){
        #pragma omp critical
        { if(nF<KEEP+16){ F[nF].a=(uint32_t)a; F[nF].b=(uint32_t)b; F[nF].cnt=cnt; nF++; } }
      } } }
  qsort(F,nF,sizeof(Fn),cmpfn);
  size_t W1=(n1+63)/64, W2=(n2+63)/64;
  uint64_t*Z1=calloc(nF*W1+1,8), *Z2=calloc(nF*W2+1,8);
  #pragma omp parallel for num_threads(nth) schedule(static)
  for(size_t f=0;f<nF;f++){ const u8*ta=TA+(size_t)F[f].a*R, *tb=TB+(size_t)F[f].b*R;
    for(size_t p=0;p<n1;p++) if(ta[n0+p]==tb[n0+p]) Z1[f*W1+p/64]|=1ULL<<(p%64);
    for(size_t p=0;p<n2;p++) if(ta[n0+n1+p]==tb[n0+n1+p]) Z2[f*W2+p/64]|=1ULL<<(p%64); }
  printf("KEPT %zu functionals  (%.0fs)\n", nF, now()-t0); fflush(stdout);
  /* search for a triple: pairwise disjoint on level 1, no common zero on level 2 */
  volatile int found=0; size_t best[3]={0,0,0}; unsigned long long scanned=0;
  #pragma omp parallel num_threads(nth)
  { size_t *C=malloc(nF*sizeof(size_t));
    #pragma omp for schedule(dynamic,4)
    for(size_t f=0;f<nF;f++){
      if(found || now()-t0>maxsec) continue;
      const uint64_t*z=Z1+f*W1; size_t nc=0;
      for(size_t g=f+1;g<nF;g++){ const uint64_t*y=Z1+g*W1; size_t w=0; for(;w<W1;w++) if(z[w]&y[w]) break; if(w==W1) C[nc++]=g; }
      for(size_t u=0;u<nc && !found;u++) for(size_t v=u+1;v<nc;v++){
        const uint64_t*y1=Z1+C[u]*W1, *y2=Z1+C[v]*W1; size_t w=0; for(;w<W1;w++) if(y1[w]&y2[w]) break; if(w<W1) continue;
        const uint64_t*a2=Z2+f*W2, *b2=Z2+C[u]*W2, *c2=Z2+C[v]*W2; for(w=0;w<W2;w++) if(a2[w]&b2[w]&c2[w]) break; if(w<W2) continue;
        #pragma omp critical
        { if(!found){ found=1; best[0]=f; best[1]=C[u]; best[2]=C[v]; } }
        break; }
      #pragma omp atomic
      scanned++;
    }
    free(C); }
  printf("SEARCH scanned %llu of %zu first functionals  (%.0fs)\n", scanned, nF, now()-t0);
  if(!found){ printf("CHAIN t=0\n"); return 0; }
  printf("CHAIN t=3\n");
  for(i=0;i<3;i++){ u8 f[KMAX]; size_t y=F[best[i]].a; for(j=0;j<ka;j++){ f[j]=y%q; y/=q; } y=F[best[i]].b; for(j=0;j<kb;j++){ f[ka+j]=y%q; y/=q; }
    printf("COL %d", i+1); for(j=0;j<k;j++){ int v=f[j]; printf(" %d", e==1? v : (v==0?-1:lg[v])); } printf("\n"); }
  return 0;
}
