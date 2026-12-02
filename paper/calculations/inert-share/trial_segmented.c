/* Segmented exact trial division, extending a previously checked lower range.
 * gcc -O3 -std=c11 trial_segmented.c -lgmp -o trial_segmented
 * ./trial_segmented 100000000 10000000000 < C2001_after_split15.txt > trial_segmented.output.json
 * The open lower bound and closed upper bound are explicit in the receipt.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>
#include <gmp.h>

int main(int argc,char **argv) {
  if(argc!=3) return 2;
  uint64_t lower=strtoull(argv[1],NULL,10),limit=strtoull(argv[2],NULL,10);
  if(lower>=limit || limit>1000000000000ULL) return 2;
  clock_t start=clock();
  uint64_t root=1;while(root+1<=limit/(root+1))root++;
  unsigned char *base=calloc(root+1,1);
  unsigned long *ps=malloc((root+1)*sizeof(unsigned long));
  if(!base || !ps)return 3;
  uint64_t countp=0;
  for(uint64_t p=2;p<=root;p++)if(!base[p]) {
    ps[countp++]=(unsigned long)p;
    if(p<=root/p)for(uint64_t j=p*p;j<=root;j+=p)base[j]=1;
  }
  free(base);
  const uint64_t block=10000000ULL;
  unsigned char *comp=malloc(block);
  if(!comp)return 3;
  mpz_t n;mpz_init(n);
  if(mpz_inp_str(n,stdin,10)==0 || mpz_cmp_ui(n,1)<=0) return 4;
  uint64_t checked=0,inert=0,found=0,blocks=0;
  printf("{\n  \"lower_exclusive\": %llu,\n  \"upper_inclusive\": %llu,\n  \"factors\": [",(unsigned long long)lower,(unsigned long long)limit);
  fflush(stdout);
  for(uint64_t lo=lower+1;lo<=limit;) {
    uint64_t hi=lo+block-1;if(hi>limit)hi=limit;
    for(uint64_t i=0;i<=hi-lo;i++)comp[i]=0;
    for(uint64_t j=0;j<countp;j++) {
      uint64_t p=ps[j];if(p>hi/p)break;
      uint64_t s=(lo+p-1)/p*p;if(s<p*p)s=p*p;
      for(uint64_t v=s;v<=hi;v+=p)comp[v-lo]=1;
    }
    for(uint64_t p=lo;p<=hi;p++)if(p>=2 && !comp[p-lo]) {
      checked++;if(p%4==3)inert++;
      if(mpz_divisible_ui_p(n,(unsigned long)p)) {
        unsigned long e=0;
        do {mpz_divexact_ui(n,n,(unsigned long)p);e++;} while(mpz_divisible_ui_p(n,(unsigned long)p));
        printf("%s{\"prime\":%llu,\"valuation\":%lu,\"mod4\":%llu}",found?",":"",(unsigned long long)p,e,(unsigned long long)(p%4));
        fflush(stdout);found++;
      }
    }
    blocks++;lo=hi+1;
  }
  printf("],\n  \"primes_checked\": %llu,\n  \"inert_primes_checked\": %llu,\n  \"blocks\": %llu,\n  \"remaining_mod4\": %lu,\n  \"cpu_seconds\": %.6f,\n  \"conclusion\": \"Every prime in the stated interval was tested by exact division.\"\n}\n",(unsigned long long)checked,(unsigned long long)inert,(unsigned long long)blocks,mpz_fdiv_ui(n,4),(double)(clock()-start)/CLOCKS_PER_SEC);
  mpz_clear(n);free(comp);free(ps);return 0;
}
