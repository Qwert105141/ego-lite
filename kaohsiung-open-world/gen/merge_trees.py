"""Tree crowns (x, z, radius) in world metres, kept by merge.py for the far ground picture."""
import numpy as np
def crowns(g):
    t = np.load(f'{g}/merged_tree.npy'); return [(a, b, r / 30) for a, b, r in t[:, :3].tolist()]
