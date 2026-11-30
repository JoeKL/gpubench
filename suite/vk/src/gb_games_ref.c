// SPDX-License-Identifier: GPL-2.0-only
#include "gb_games_ref.h"
#include "gb_common.h"

void
gb_tile_reduce_fill_input(uint32_t *in, uint32_t w, uint32_t h)
{
   for (uint32_t y = 0; y < h; y++)
      for (uint32_t x = 0; x < w; x++) {
         uint32_t v = x * 0x9e3779b1u ^ y * 0x85ebca77u;
         v ^= v >> 15;
         v *= 0x2c1b3c6du;
         v ^= v >> 12;
         /* 0x3c000000 .. 0x3f7fffff: floats from 2^-7 to just below 1 */
         in[(size_t)y * w + x] = 0x3c000000u + v % 0x03800000u;
      }
}

uint32_t
gb_tile_reduce_ref(const uint32_t *in, uint32_t w, uint32_t h, uint32_t tile, uint32_t *out)
{
   uint32_t tx = (w + tile - 1) / tile, ty = (h + tile - 1) / tile;
   for (uint32_t j = 0; j < ty; j++)
      for (uint32_t i = 0; i < tx; i++) {
         uint32_t mn = UINT32_MAX, mx = 0, sum = 0;
         for (uint32_t y = j * tile; y < (j + 1) * tile && y < h; y++)
            for (uint32_t x = i * tile; x < (i + 1) * tile && x < w; x++) {
               uint32_t v = in[(size_t)y * w + x];
               mn = v < mn ? v : mn;
               mx = v > mx ? v : mx;
               sum += v;
            }
         uint32_t *o = out + ((size_t)j * tx + i) * 4;
         o[0] = mn;
         o[1] = mx;
         o[2] = sum;
         o[3] = 0;
      }
   return gb_crc32(out, (size_t)tx * ty * 16);
}
