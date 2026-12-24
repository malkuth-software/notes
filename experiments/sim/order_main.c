#include <stdint.h>
#include <stdio.h>
uint64_t bad_order(const uint64_t*,uint64_t);
uint64_t good_order(const uint64_t*,uint64_t);
int main(int argc,char** argv) {
    static uint64_t table[64] __attribute__((aligned(64)));
    table[0]=3; table[8]=5; table[16]=7; table[24]=11;
    (void)argv;
    const uint64_t rounds=200000;
    const uint64_t got=argc>1?good_order(table,rounds):bad_order(table,rounds);
    printf("%llu\n",(unsigned long long)got);
    return got==rounds*(9+25+49+121)?0:1;
}
