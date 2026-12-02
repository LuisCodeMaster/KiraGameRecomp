/* The 3D engine (gx.c): geometry commands in, the 3D layer out. Game thread. */
#pragma once
#include <stdint.h>

void gx_write(uint32_t off, uint32_t v); /* a 32-bit write to I/O 0x400-0x5FF (the GX FIFO and command ports) */
void gx_swap(uint32_t param);            /* SWAP_BUFFERS: the polygons sent so far become the next frame's layer */
int gx_frame_start(void);                /* line 0: shows the layer the last SWAP_BUFFERS made; 1 if a new one */
/* Row y of the shown 3D layer, 256 pixels: 0 none, else bit 31, colour bits 0-14, alpha (0-31) bits 16-20. */
const uint32_t *gx_line(int y);
void gx_reset(void);

/* Kira Game Recomp: the 3D layer drawn at k times the DS's resolution (1 to GX_SCALE_MAX), for the display to show
 * over the native picture where the 3D layer is on top (video.c records where, display.c draws it). */
#define GX_SCALE_MAX 4
void gx_set_scale(int k); /* the scale the display wants (any thread); EGG_3D_SCALE overrides it */
int gx_scale(void);
/* Textures without HD art smoothed (bicubic, 4x) when the layer is drawn larger (any thread; 3D textures setting). */
void gx_set_smooth(int on);       /* the scale the layers are drawn at from the next SWAP_BUFFERS (any thread) */
/* Copies the shown layer at its scale (256k x 192k pixels: 0 none, else bit 31 | alpha (0-31) << 24 | blue << 16 |
 * green << 8 | red) into out; returns k (1: nothing copied). */
int gx_copy_hd(uint32_t *out);
