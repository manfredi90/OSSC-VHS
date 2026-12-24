//
// VHS firmware 1.2.2: the output clock follows the tape.
//
// The output clock (27MHz, FPGA PLL) is moved by dynamic phase steps of the
// PLL output, 1/8 of a VCO period each (675MHz: 185ps, 1/200 of a clock),
// spread evenly in time: every output line and every output frame keeps
// exactly the CEA length in clocks, only the clock is a few ppm to a few
// hundred ppm faster or slower.
//
//   steps per clk = err / 8192      (err > 0, output late: faster clock)
//
// err: lag of the output at the last input frame start, output clocks, from
// the scan converter (within +-half a line, 864: steps at least 9 clocks
// apart, clock within +-530ppm). It changes once per input frame and is read
// from another clock domain (one register; a value caught while changing
// lasts one clock: at most one step out of place).
//
// Loop: per input frame (576i / 480i: 1080000 / 900900 clocks) the lag drops
// by err x frame / 8192 / 200 = 0.66 / 0.55 of itself: a jump of the tape is
// made up in 3-4 frames (up to ~570 clocks per frame; 1.0-1.2: 224 / 160 at
// most, on the lines above the picture), without overshoot.
//
module pll_trim (
    input clk,                      // = scanclk of the PLL (27MHz)
    input signed [10:0] err,
    output reg phasestep,           // 3 clocks high, 2 or more low
    output reg phaseupdown          // 1 = up: output edges later (slower)
);

localparam SHIFT = 13;              // steps per clk = err / 2^SHIFT

reg signed [10:0] rate = 11'sd0;
reg [SHIFT-1:0] acc = 0;
reg [2:0] ctr = 3'h0;
wire [SHIFT:0] sum = {1'b0, acc} + {1'b0, {(SHIFT-11){rate[10]}}, rate};
wire step = sum[SHIFT] ^ rate[10];  // carry (positive rate) / borrow (negative)

initial phasestep = 1'b0;
initial phaseupdown = 1'b0;

always @(posedge clk) begin
    rate <= err;
    acc <= sum[SHIFT-1:0];
    if (ctr != 3'h0) begin
        ctr <= ctr - 1'b1;
        phasestep <= (ctr > 3'h2);
    end else if (step) begin
        ctr <= 3'h4;
        phasestep <= 1'b1;
        phaseupdown <= rate[10];
    end
end

endmodule
