// cvbs_decoder: samples in (G, sync bits: 0 = hs, 1 = vs; one byte each), Y Cb Cr hs out
#include "Vcvbs_decoder.h"
#include "verilated.h"
#include <cstdio>
#include <cstdlib>
int main(int c, char **v) {
    Vcvbs_decoder d; FILE *i = fopen(v[1], "rb"), *o = fopen(v[2], "wb"); unsigned h[3]; unsigned char b[2], q[5];
    if (fread(h, 4, 3, i) != 3) return 1;
    d.cfg = h[0]; d.hc = h[1]; d.inc = h[2]; d.R_i = 0x80; d.B_i = 0x80; d.clk = 0; d.eval();
    while (fread(b, 1, 2, i) == 2) {
        d.G_i = b[0]; d.HS_i = b[1] & 1; d.VS_i = (b[1] >> 1) & 1; d.side_i = b[1] & 3; d.eval(); d.clk = 1; d.eval(); d.clk = 0; d.eval();
        q[0] = d.G_o; q[1] = d.B_o; q[2] = d.R_o; q[3] = d.side_o; q[4] = d.status >> 24; fwrite(q, 1, 5, o);
    }
    fclose(o); return 0;
}
