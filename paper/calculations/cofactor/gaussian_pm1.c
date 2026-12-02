/* Norm-one Gaussian p+1 stage, using GMP and an exact lcm exponent.
 * Build: cc -O3 gaussian_pm1.c -lgmp -o gaussian_pm1
 * Run: ./gaussian_pm1 INPUT_DECIMAL EXPONENT_HEX
 * The element is (3+4i)/5. For an inert odd prime p not dividing 5,
 * Frobenius gives z^p=conj(z)=z^{-1}, so ord(z) divides p+1.
 * A failed gcd test has no factor-size or splitting conclusion.
 */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <gmp.h>
static void div5mod(mpz_t x,const mpz_t n,unsigned inv_n5){
  unsigned r=mpz_fdiv_ui(x,5),k=((5-r)*inv_n5)%5;
  if(k)mpz_addmul_ui(x,n,k);
  if(!mpz_divisible_ui_p(x,5))abort();
  mpz_divexact_ui(x,x,5);
}
int main(int argc,char**argv){
 if(argc!=3){fprintf(stderr,"input and exponent required\n");return 2;}
 FILE*fn=fopen(argv[1],"r");FILE*fe=fopen(argv[2],"r");
 if(!fn||!fe)return 3;
 mpz_t n,e,a,b,u,v,t,g1,g2,gboth;
 mpz_inits(n,e,a,b,u,v,t,g1,g2,gboth,NULL);
 if(!mpz_inp_str(n,fn,10)||!mpz_inp_str(e,fe,16))return 4;
 fclose(fn);fclose(fe);
 unsigned nr=mpz_fdiv_ui(n,5),inv=1;
 if(!nr){fprintf(stderr,"input divisible by5\n");return 5;}
 while((nr*inv)%5!=1)inv++;
 struct timespec ts,te;clock_gettime(CLOCK_MONOTONIC,&ts);
 mpz_set_ui(a,1);mpz_set_ui(b,0);
 size_t bits=mpz_sizeinbase(e,2);
 for(size_t idx=bits;idx>0;idx--){
  /* a^2+b^2=1 allows two large products instead of three. */
  mpz_mul(u,a,a);mpz_mul_2exp(u,u,1);mpz_sub_ui(u,u,1);mpz_mod(u,u,n);
  mpz_mul(v,a,b);mpz_mul_2exp(v,v,1);mpz_mod(v,v,n);
  mpz_set(a,u);mpz_set(b,v);
  if(mpz_tstbit(e,idx-1)){
   mpz_mul_ui(u,a,3);mpz_submul_ui(u,b,4);mpz_mod(u,u,n);
   mpz_mul_ui(v,a,4);mpz_addmul_ui(v,b,3);mpz_mod(v,v,n);
   div5mod(u,n,inv);div5mod(v,n,inv);mpz_set(a,u);mpz_set(b,v);
  }
 }
 mpz_mul(u,a,a);mpz_addmul(u,b,b);mpz_sub_ui(u,u,1);mpz_mod(u,u,n);
 if(mpz_sgn(u)!=0){fprintf(stderr,"norm invariant failed\n");return 6;}
 mpz_sub_ui(t,a,1);mpz_gcd(g1,t,n);mpz_gcd(g2,b,n);mpz_gcd(gboth,g1,g2);
 clock_gettime(CLOCK_MONOTONIC,&te);double secs=(te.tv_sec-ts.tv_sec)+(te.tv_nsec-ts.tv_nsec)/1e9;
 gmp_printf("{\"exponent_bits\":%zu,\"seconds\":%.9f,\"real_residue\":\"%Zd\",\"imaginary_residue\":\"%Zd\",\"gcd_real_minus_one\":\"%Zd\",\"gcd_imaginary\":\"%Zd\",\"gcd_both\":\"%Zd\",\"norm_invariant_checked\":true}\n",bits,secs,a,b,g1,g2,gboth);
 mpz_clears(n,e,a,b,u,v,t,g1,g2,gboth,NULL);return 0;
}
