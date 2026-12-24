//
// Copyright (C) 2015-2023  Markus Hiienkari <mhiienka@niksula.hut.fi>
//
// This file is part of Open Source Scan Converter project.
//
// This program is free software: you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation, either version 3 of the License, or
// (at your option) any later version.
//
// This program is distributed in the hope that it will be useful,
// but WITHOUT ANY WARRANTY; without even the implied warranty of
// MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
// GNU General Public License for more details.
//
// You should have received a copy of the GNU General Public License
// along with this program.  If not, see <http://www.gnu.org/licenses/>.
//

#ifndef AVCONFIG_H_
#define AVCONFIG_H_

#include "alt_types.h"
#include "sysconfig.h"

#define SIGNED_NUMVAL_ZERO  128

#define SCANLINESTR_MAX     15
#define SL_HYBRIDSTR_MAX    28
#define H_MASK_MAX          255
#define V_MASK_MAX          63
#define HV_MASK_MAX_BR      15
#define VIDEO_LPF_MAX       5
#define SAMPLER_PHASE_MAX   31
#define SYNC_VTH_MAX        31
#define VSYNC_THOLD_MIN     10
#define VSYNC_THOLD_MAX     200
#define SD_SYNC_WIN_MAX     255
#define PLL_COAST_MAX       10
#define REVERSE_LPF_MAX     31
#define COARSE_GAIN_MAX     15
#define ALC_H_FILTER_MAX    7
#define ALC_V_FILTER_MAX    10
#define CLAMP_OFFSET_MIN    (SIGNED_NUMVAL_ZERO-100)
#define CLAMP_OFFSET_MAX    (SIGNED_NUMVAL_ZERO+100)
#define DS_HPOS_MIN         (SIGNED_NUMVAL_ZERO-40)
#define DS_HPOS_MAX         (SIGNED_NUMVAL_ZERO+40)
#define DS_VPOS_MIN         (SIGNED_NUMVAL_ZERO-12)
#define DS_VPOS_MAX         (SIGNED_NUMVAL_ZERO+12)
#define DS_WIDTH_MIN        (SIGNED_NUMVAL_ZERO-22)
#define DS_WIDTH_MAX        (SIGNED_NUMVAL_ZERO+7)

#define SL_MODE_MAX         2
#define SL_TYPE_MAX         2

#define AUDIO_GAIN_M12DB    0
#define AUDIO_GAIN_0DB      12
#define AUDIO_GAIN_12DB     24
#define AUDIO_GAIN_MAX      AUDIO_GAIN_12DB

#define L5FMT_1920x1080     0
#define L5FMT_1600x1200     1
#define L5FMT_1920x1200     2

// CVBS firmware: AV2 is the decoder input (Composite on Y, S-Video on Y + Pb)
static const char *avinput_str[] = { "Test pattern", "AV1_RGBS", "AV1_RGsB", "AV1_YPbPr", "AV2 S-Video", "AV2 Composite", "AV3_RGBHV", "AV3_RGBS", "AV3_RGsB", "AV3_YPbPr", "Last used" };

typedef enum {
    AV_TESTPAT      = 0,
    AV1_RGBs        = 1,
    AV1_RGsB        = 2,
    AV1_YPBPR       = 3,
    AV2_YPBPR       = 4,
    AV2_RGsB        = 5,
    AV3_RGBHV       = 6,
    AV3_RGBs        = 7,
    AV3_RGsB        = 8,
    AV3_YPBPR       = 9,
    AV_LAST         = 10
} avinput_t;

typedef struct {
    alt_u8 r_f_off;
    alt_u8 g_f_off;
    alt_u8 b_f_off;
    alt_u8 r_f_gain;
    alt_u8 g_f_gain;
    alt_u8 b_f_gain;
    alt_u8 c_gain;
} __attribute__((packed)) color_setup_t;

typedef struct {
    /* P-LM mode options */
    alt_u8 pm_240p;
    alt_u8 pm_384p;
    alt_u8 pm_480i;
    alt_u8 pm_480p;
    alt_u8 pm_1080i;
    alt_u8 pt_mode;
    alt_u8 l2_mode;
    alt_u8 l3_mode;
    alt_u8 l4_mode;
    alt_u8 l5_mode;
    alt_u8 l6_mode;
    alt_u8 l5_fmt;
    alt_u8 s480p_mode;
    alt_u8 s400p_mode;
    alt_u8 upsample2x;
    alt_u8 ar_256col;
    alt_u8 default_vic;
    alt_u8 clamp_offset;
    alt_u8 tvp_hpll2x;
    alt_u8 adc_pll_bw;
    alt_u8 fpga_pll_bw;
    alt_u8 panasonic_hack;
    alt_u8 o480p_pbox;
    alt_u8 hdmi_pr2x_disable;

    /* Postprocessing settings */
    alt_u8 sl_mode;
    alt_u8 sl_type;
    alt_u8 sl_hybr_str;
    alt_u8 sl_method;
    alt_u8 sl_altern;
    alt_u8 sl_str;
    alt_u8 sl_id;
    alt_u8 sl_cust_l_str[6];
    alt_u8 sl_cust_c_str[6];
    alt_u8 sl_cust_iv_x;
    alt_u8 sl_cust_iv_y;
    alt_u8 mask_br;
    alt_u8 mask_color;
    alt_u8 reverse_lpf;
    alt_u8 shmask_mode;
    alt_u8 shmask_str;
    alt_u8 lumacode_mode;
    alt_u8 lumacode_pal;

    /* AFE settings */
    alt_u8 sync_vth;
    alt_u8 linelen_tol;
    alt_u8 vsync_thold;
    alt_u8 pre_coast;
    alt_u8 post_coast;
    alt_u8 ypbpr_cs;
    alt_u8 video_lpf;
    alt_u8 sync_lpf;
    alt_u8 stc_lpf;
    alt_u8 alc_h_filter;
    alt_u8 alc_v_filter;
    color_setup_t col;
    alt_u8 full_vs_bypass;

    /* Audio settings */
    alt_u8 audio_dw_sampl;
    alt_u8 audio_swap_lr;
    alt_u8 audio_gain;
    alt_u8 audio_mono;

    /* TX / extra settings */
    alt_u8 tx_mode;
    alt_u8 hdmi_itc;
    alt_u8 hdmi_ar;
    alt_u8 hdmi_hdr;
    alt_u8 hdmi_vrr;
    alt_u8 full_tx_setup;
    alt_u8 av3_alt_rgb;
    avinput_t link_av;

    /* Downscaler settings */
    alt_u8 ds_csync;        // ds_csync_t: CSync on HSYNC (Off/XOR/AND)
    alt_u8 ds_out_range;    // HDMI RGB range: 0 = full 0-255, 1 = limited 16-235, 2 = 16-255 (was: v0.17 sampling phase, reset on settings < v4)
    alt_u8 ds_720p_ar;      // 720p: 0 = full 16:9 (squeezed), 1 = center 4:3, 2 = wide (180 lines, letterboxed)
    alt_u8 ds_hfilt_off;    // Standard sampling only (not in the menu): 0 = horizontal 2:1 filter on
    alt_u8 ds_vblend_off;   // 0 = line blending on
    alt_u8 ds_480i;         // output: 0 = 240p, 1 = 480i
    alt_u8 ds_vphase;       // line group phase 0..2 (align with integer-scaled content)
    alt_u8 ds_i2p;          // 480i/576i input: 0 = passthrough, 1 = 240p/288p (both fields on the same lines)
    alt_u8 ds_flicker;      // 480i output flicker filter 0 (off) .. 4 (480p/VGA/576p, HD/PC sources; was: v1.1.2 480i -> 240p filter)
    alt_u8 ds_hpos;         // H position (SIGNED_NUMVAL_ZERO = centered; 0 = unset)
    alt_u8 ds_vpos;         // V position (SIGNED_NUMVAL_ZERO = default; 0 = unset)
    alt_u8 ds_native;       // 0 = standard sampling, 1 = full resolution (fixed to 1, not in the menu)
    alt_u8 ds_width;        // full resolution: width = 100% + (ds_width - SIGNED_NUMVAL_ZERO) %, 100% = 80% of the line (0 = unset)
    alt_u8 ds_fixlines;     // 240p: 0 = 260-264 lines (fine width steps), 1 = always 262 lines (fixed to 0, not in the menu)
    alt_u8 cv_sharp;        // CVBS sharpness 0-7 (0.30; was ds_unused3, 480p / VGA sampling phase of v0.17)
    alt_u8 ds_tp_sel;       // test pattern: 0 = gray, 1 = grid, 2 = monoscope, 3 = RGB (not kept: 0 at start; was: v1.1.2 test field order)

    /* CVBS decoder settings (cv_std .. cv_clamp are compared as a block) */
    alt_u8 cv_std;          // colour system: cv_std_t
    alt_u8 cv_sat;          // saturation, 5% steps (20 = 100%)
    alt_u8 cv_hue;          // hue, degrees (SIGNED_NUMVAL_ZERO = 0)
    alt_u8 cv_contrast;     // contrast, 2% steps (50 = 100%)
    alt_u8 cv_bright;       // brightness (SIGNED_NUMVAL_ZERO = 0)
    alt_u8 cv_adcgain;      // TVP7002 coarse gain 0-15 (gain 0.5 + n/10)
    alt_u8 cv_bgate;        // burst gate start (samples from the hsync leading edge)
    alt_u8 cv_notch_off;    // luma notch: 0 = on (VHS firmware: plain notch only; CVBS: adaptive), 1 = off
    alt_u8 cv_retime_off;   // 0 = luma re-timed on the sync edge with the 27MHz xtal clock (0.14; was 0.12 ref. interp., frequency loop)
    alt_u8 cv_adcofs;       // Y blank level: mid-level clamp (ADC code 128) + coarse offset, x1 code (SIGNED_NUMVAL_ZERO = 0)
    alt_u8 cv_edge;         // (VHS firmware: not used, CVBS: chroma suppression at luma edges)
    alt_u8 cv_clamp;        // TVP7002 clamp start, pixels after the hsync trailing edge
    alt_u8 cv_line2x;       // VHS output: 0 = Archive (480i / 576i, CEA 1440 with pixel repetition), 1 = View (480p / 576p, bob); 27MHz
    /* added in settings v4 (0.6): keep at the end (v3 settings are migrated) */
    alt_u8 cv_reffilt;      // colour reference low-pass over lines: 0 auto (on with the xtal clock, else off), 1 off, 2 on (1/8) (0.14; was ramp gain, sharpness)
    alt_u8 cv_xtal;         // sample clock: 0 = TVP7002 H-PLL (line-locked), 1 = 27MHz crystal (EXT_CLK) (was 0.6 chroma delay, 0.8 ref. filter)
    /* added in settings v6 (0.37): keep at the end (v3-v5 settings are migrated) */
    alt_u8 cv_setup;        // NTSC 7.5 IRE setup removed: 0 = auto (NTSC, NTSC 4.43, PAL-M), 1 = off, 2 = on
    /* VHS firmware */
    alt_u8 cv_lockstep;     // not used since 1.2.2 (was Frame lock step), kept for the layout of the saved settings
    alt_u8 cv_paldl_off;    // PAL delay line (chroma of two lines averaged, PAL standards): 0 = on, 1 = off
    alt_u8 cv_mask_l;       // picture border masked: left / right (pixels of the 720 wide picture, 0-CV_MASK_H_MAX),
    alt_u8 cv_mask_r;
    alt_u8 cv_mask_t;       // top / bottom (lines of a field, 0-CV_MASK_V_MAX)
    alt_u8 cv_mask_b;
} __attribute__((packed)) avconfig_t;

#define CV_MASK_H_MAX 64
#define CV_MASK_V_MAX 40

int set_default_profile(int update_cc);
int reset_profile();
int load_profile();
int save_profile();
int load_profile_sd();
int save_profile_sd();

#endif
