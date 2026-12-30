"""Decal textures of a swapped-in AC cabin (badges, switch symbols, knob stitching, shift patterns) carry alpha cut-outs;
unmasked their transparent area renders white (C6 door switches, shifter tops: user 2026-11-26). Marks every T-prefixed
slot whose source image is 30..99% transparent as masked (100% = alpha used as a gloss map, e.g. AC belts)."""
import os
import numpy as np
from PIL import Image


def auto_mask(s, prefix):
    added = []
    for slot, f in s.get("texture_sources", {}).items():
        if not slot.startswith(prefix) or slot in s.get("masked_texture_slots", []):
            continue
        path = os.path.join(os.path.expanduser(s.get("texture_dirs", {}).get(slot, "")), f)
        try:
            a = np.array(Image.open(path).convert("RGBA"))[..., 3]
        except Exception:
            continue
        t = float((a < 128).mean())
        # main cabin atlases / carbon weave carry a gloss map in alpha, not cut-outs: masking them deleted most of the
        # 997 and Cayman cabins and the 350Z carbon trim (user 2026-11-27: see-through 997 cabin)
        if any(k in f.lower() for k in ("interior_lod0", "carbon")) and not slot.endswith("M"):   # *M = deliberate masked copy (997 badges)
            continue
        if 0.3 <= t <= 0.99:
            added.append(slot)
    s["masked_texture_slots"] = sorted(set(s.get("masked_texture_slots", [])) | set(added))
    print("auto-masked decal slots:", added)
    return added
