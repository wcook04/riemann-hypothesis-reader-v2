/* Exact exhaustive trial division of the input by every prime <= limit.
 * gcc -O3 -std=c11 trial_bound.c -lgmp -o trial_bound
 * ./trial_bound 100000000 < C2001_after_split15.txt > trial_bound.output.json
 * GMP mpz_divisible_ui_p is exact; no probable-prime test is used.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>
#include <gmp.h>

int main(int argc,char **argv) {
  if(argc!=2) return 2;
  unsigned long lim=strtoul(argv[1],NULL,10);
  if(lim<2 || lim>1000000000UL) return 2;
  clock_t start=clock();
  unsigned char *composite=calloc(lim+1,1);
  if(!composite) return 3;
  for(unsigned long p=2;p<=lim/p;p++)
    if(!composite[p]) for(unsigned long k=p*p;k<=lim;k+=p) composite[k]=1;
  mpz_t n;mpz_init(n);
  if(mpz_inp_str(n,stdin,10)==0 || mpz_cmp_ui(n,1)<=0) return 4;
  unsigned long checked=0,found=0;
  printf("{\n  \"limit\": %lu,\n  \"factors\": [",lim);
  for(unsigned long p=2;p<=lim;p++) if(!composite[p]) {
    checked++;
    if(mpz_divisible_ui_p(n,p)) {
      unsigned long e=0;
      do {mpz_divexact_ui(n,n,p);e++;} while(mpz_divisible_ui_p(n,p));
      printf("%s{\"prime\":%lu,\"valuation\":%lu,\"mod4\":%lu}",found?",":"",p,e,p%4);
      found++;
    }
  }
  printf("],\n  \"primes_checked\": %lu,\n  \"remaining_mod4\": %lu,\n  \"cpu_seconds\": %.6f,\n  \"conclusion\": \"Every prime at most limit was tested by exact division.\"\n}\n",checked,mpz_fdiv_ui(n,4),(double)(clock()-start)/CLOCKS_PER_SEC);
  mpz_clear(n);free(composite);return 0;
}
