Test builds
===========

- `ossc_vhs_v1.0.1.bin`: frame lock correction spread over every line of the field (picture lines too), at most 1 clock per line. Set Frame lock step to 1 clock.
- `ossc_vhs_v1.0.2.bin`: correction in the back porch lines only (as 1.0), smallest step that is enough (1 clock when possible), at most Frame lock step.
- `ossc_vhs_v1.2.1.bin`: YCbCr test. The decoder outputs BT.601 YCbCr (footroom and headroom kept) and the HDMI transmitter sends it as it is (TX mode HDMI (YCbCr444)) or converts it to RGB (HDMI (RGB), HDMI range Full or Limited). Otherwise as 1.2.

Not releases: for tests only.
