"""Convert dio_SEED_id.exr -> dio_SEED_id.npz (gx, gy, code) using bpy."""
import sys, numpy as np, bpy
seed = sys.argv[1]
import os
img = bpy.data.images.load(os.path.abspath(f"dio_{seed}_id.exr"))
w, h = img.size
px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px)
px = px.reshape(h, w, 4)[::-1]
np.savez_compressed(f"dio_{seed}_id.npz", gx=px[..., 0].astype(np.float32), gy=px[..., 1].astype(np.float32),
                    code=np.round(px[..., 2]).astype(np.int16), alpha=px[..., 3])
print("ok", w, h, np.unique(np.round(px[..., 2]).astype(int))[:20])
