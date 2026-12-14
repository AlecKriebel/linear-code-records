/* Independent brute-force verifier for the minimum distance of a linear code over GF(q), q in {2,3,4,5,7,8,9}.
 * Input (stdin):  q n k   followed by k rows of n tokens.
 *   prime q      : token = integer 0..q-1
 *   q = 4, 8, 9  : token = -1 for 0, e (0..q-2) for w^e, where w is a root of the Conway polynomial
 *                  (GF(4): w^2=w+1, GF(8): w^3=w+1, GF(9): w^2=w+1 i.e. x^2+2x+2) -- the same w as in Magma/Sage.
 * Output: rank, minimum distance, number of minimum-weight codewords, full weight distribution.
 * Enumerates every codeword up to scalar multiples (messages with first nonzero coordinate 1).
 * This file shares no code with the search programme.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8;
static int q, p, e, n, k;
static u8 addt[16][16], mult[16][16];
static int pw[16];        /* pw[i] = internal code of w^i  */
/* internal code of an element: base-p digits of its coordinate vector w.r.t. 1,w,w^2 */
static void build_field(void){
  int i,a,b;
  if(q==2||q==3||q==5||q==7){ p=q; e=1; for(a=0;a<q;a++)for(b=0;b<q;b++){ addt[a][b]=(a+b)%q; mult[a][b]=(a*b)%q; } return; }
  if(q==4){p=2;e=2;} else if(q==8){p=2;e=3;} else if(q==9){p=3;e=2;} else { fprintf(stderr,"bad q\n"); exit(2); }
  /* w^e expressed in lower powers: GF(4): w^2 = 1 + w ; GF(8): w^3 = 1 + w ; GF(9): w^2 = 1 + w */
  int red[3]={1,1,0};
  int vec[16][3]; memset(vec,0,sizeof vec);
  int cur[3]={1,0,0};
  for(i=0;i<q-1;i++){
    int code=0, mulp=1, j; for(j=0;j<e;j++){ code+=cur[j]*mulp; mulp*=p; }
    pw[i]=code; for(j=0;j<e;j++) vec[code][j]=cur[j];
    /* multiply by w */
    int top=cur[e-1], nx[3]={0,0,0};
    for(j=e-1;j>=1;j--) nx[j]=cur[j-1];
    nx[0]=0;
    for(j=0;j<e;j++) nx[j]=(nx[j]+top*red[j])%p;
    for(j=0;j<e;j++) cur[j]=nx[j];
  }
  if(!(cur[0]==1 && (e<2||cur[1]==0) && (e<3||cur[2]==0))){ fprintf(stderr,"w is not of order q-1\n"); exit(2); }
  int lg[16]; for(i=0;i<16;i++) lg[i]=-1; for(i=0;i<q-1;i++) lg[pw[i]]=i;
  for(a=0;a<q;a++)for(b=0;b<q;b++){
    int j, code=0, mulp=1, va[3], vb[3], x=a, y=b;
    for(j=0;j<e;j++){ va[j]=x%p; x/=p; vb[j]=y%p; y/=p; }
    for(j=0;j<e;j++){ code+=((va[j]+vb[j])%p)*mulp; mulp*=p; }
    addt[a][b]=code;
    mult[a][b]=(a==0||b==0)?0:pw[(lg[a]+lg[b])%(q-1)];
  }
}
static u8 G[64][512];
static u8 RM[64][16][512];
static unsigned long long hist[1024];
static u8 st[65][512];
static void rec(int pos){
  int c,x;
  if(pos==k-1){
    /* last coordinate: loop over all q values */
    const u8*a=st[pos];
    for(c=0;c<q;c++){ const u8*b=RM[pos][c]; int w=0; const u8*ad=addt[0]; (void)ad;
      for(x=0;x<n;x++) w+=(addt[a[x]][b[x]]!=0);
      hist[w]++; }
    return;
  }
  for(c=0;c<q;c++){ const u8*a=st[pos]; const u8*b=RM[pos][c]; u8*o=st[pos+1]; for(x=0;x<n;x++) o[x]=addt[a[x]][b[x]]; rec(pos+1); }
}
int main(void){
  int i,j,c,x;
  if(scanf("%d %d %d",&q,&n,&k)!=3) return 2;
  build_field();
  for(i=0;i<k;i++) for(j=0;j<n;j++){ int t; if(scanf("%d",&t)!=1){ fprintf(stderr,"short input\n"); return 2; }
    if(e==1){ if(t<0||t>=q){ fprintf(stderr,"bad token\n"); return 2; } G[i][j]=t; } else { if(t<-1||t>q-2){ fprintf(stderr,"bad token\n"); return 2; } G[i][j]=(t<0)?0:pw[t]; } }
  /* rank */
  { static u8 M[64][512]; int rk=0, col; memcpy(M,G,sizeof M);
    for(col=0;col<n&&rk<k;col++){ int piv=-1; for(i=rk;i<k;i++) if(M[i][col]){piv=i;break;} if(piv<0) continue;
      if(piv!=rk){ u8 tmp[512]; memcpy(tmp,M[piv],512); memcpy(M[piv],M[rk],512); memcpy(M[rk],tmp,512); }
      int inv=0; for(c=1;c<q;c++) if(mult[M[rk][col]][c]==1) inv=c;
      for(x=0;x<n;x++) M[rk][x]=mult[M[rk][x]][inv];
      for(i=0;i<k;i++) if(i!=rk&&M[i][col]){ int f=M[i][col]; int nf=0; for(c=0;c<q;c++) if(addt[f][c]==0) nf=c;
        for(x=0;x<n;x++) M[i][x]=addt[M[i][x]][mult[nf][M[rk][x]]]; }
      rk++; }
    printf("rank=%d (k=%d)\n",rk,k); if(rk!=k){ printf("RANK DEFICIENT\n"); return 1; } }
  for(i=0;i<k;i++) for(c=0;c<q;c++) for(x=0;x<n;x++) RM[i][c][x]=mult[c][G[i][x]];
  for(int lead=0;lead<k;lead++){
    memcpy(st[lead+1],RM[lead][1],512);
    if(lead==k-1){ int w=0; for(x=0;x<n;x++) w+=(st[k][x]!=0); hist[w]++; }
    else rec(lead+1);
  }
  unsigned long long total=0; int dmin=-1;
  for(i=0;i<=n;i++) if(hist[i]){ if(dmin<0) dmin=i; total+=hist[i]; }
  printf("q=%d n=%d k=%d codewords_checked(up to scalars)=%llu\n",q,n,k,total);
  printf("MINIMUM_DISTANCE=%d  A_d=%llu\n",dmin,hist[dmin]*(unsigned long long)(q-1));
  printf("weight distribution (weight:count, all nonzero codewords):");
  for(i=0;i<=n;i++) if(hist[i]) printf(" %d:%llu",i,hist[i]*(unsigned long long)(q-1));
  printf("\n");
  return 0;
}
