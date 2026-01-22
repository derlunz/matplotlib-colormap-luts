#!/usr/bin/env python3
"""
create_matplotlib_lut.py — Create 1D or 3D LUTs from Matplotlib colormaps.

Primary target is software that supports 3D LUTs for color grading, for example
Gimp, Blender, Gimp, G'MIC, Krita, Affinity Suite, Adobe Photoshop, 
Adobe After Effects, Final Cut Pro, DaVinci Resolve, etc.

Outputs:
  - .cube (1D or 3D LUT: input gray/RGB in [0..1] -> RGB out)
  - .png  (LUT strip, e.g. 256x1)

Examples:
  # Create 3D LUT for Adobe/Affinity/Gimp/G'MIC/.... (default)
  python create_matplotlib_lut.py --cmap viridis --out viridis.cube
  
  # 1D LUT (grayscale input -> colored output)
  python create_matplotlib_lut.py --cmap tab20 --lut-type 1d --out tab20.cube
  
  # Discrete/categorical
  python create_matplotlib_lut.py --cmap tab20 --mode discrete --lut-type 3d --out tab20.cube

Depsendencies:
  pip install numpy matplotlib pillow
"""

from __future__ import annotations

import argparse
import sys
import os
from typing import List, Tuple

import numpy as np

def clamp01(x: np.ndarray) -> np.ndarray:
    return np.clip(x, 0.0, 1.0)

def list_matplotlib_cmaps() -> List[str]:
    """List all available matplotlib colormaps (excluding _r variants)."""
    import matplotlib.cm as cm
    return sorted([cmap for cmap in cm._colormaps() if not cmap.endswith('_r')])

def get_matplotlib_cmap_type(name: str) -> str:
    """Detect matplotlib colormap type: sequential, diverging, perceptual, cyclic, qualitative, or unknown."""
    import matplotlib.cm as cm
    
    # Strip _r suffix to check base name
    base_name = name[:-2] if name.endswith('_r') else name
    
    # Try to find in matplotlib.cm's organized lists (deprecated but still present)
    try:
        if hasattr(cm, 'sequential') and base_name in cm.sequential:
            return 'sequential'
        if hasattr(cm, 'diverging') and base_name in cm.diverging:
            return 'diverging'
        if hasattr(cm, 'perceptual') and base_name in cm.perceptual:
            return 'perceptual'
        if hasattr(cm, 'cyclic') and base_name in cm.cyclic:
            return 'cyclic'
        if hasattr(cm, 'qualitative') and base_name in cm.qualitative:
            return 'qualitative'
    except (AttributeError, TypeError):
        pass
    
    # Hardcoded known colormaps by type
    qualitative = {'Accent', 'Dark2', 'Paired', 'Pastel1', 'Pastel2', 'Set1', 'Set2', 'Set3',
                   'tab10', 'tab20', 'tab20b', 'tab20c'}
    sequential = {'Blues', 'BuGn', 'BuPu', 'GnBu', 'Greens', 'Greys', 'Oranges', 'OrRd',
                  'PuBu', 'PuBuGn', 'PuRd', 'Purples', 'RdPu', 'Reds', 'YlGn', 'YlGnBu',
                  'YlOrBr', 'YlOrRd', 'afmhot', 'binary', 'bone', 'cool', 'copper', 'gray',
                  'hot', 'inferno', 'magma', 'pink', 'plasma', 'spring', 'summer', 'viridis',
                  'winter', 'cividis', 'turbo'}
    diverging = {'BrBG', 'coolwarm', 'PiYG', 'PRGn', 'PuOr', 'RdBu', 'RdGy', 'RdYlBu',
                 'RdYlGn', 'Spectral', 'seismic'}
    cyclic = {'hsv', 'twilight', 'twilight_shifted'}
    
    if base_name in qualitative:
        return 'qualitative'
    elif base_name in sequential:
        return 'sequential'
    elif base_name in diverging:
        return 'diverging'
    elif base_name in cyclic:
        return 'cyclic'
    
    # Fallback: infer from name
    name_lower = base_name.lower()
    if any(x in name_lower for x in ['tab', 'set', 'paired', 'pastel', 'dark', 'accent']):
        return 'qualitative'
    
    return 'sequential'  # Default to sequential for unknown

def parse_args() -> argparse.Namespace:
    prog_name=os.path.basename(sys.argv[0])
    p = argparse.ArgumentParser(
        description="Create 1D or 3D LUTs from Matplotlib colormaps.",
        epilog=f"""
Examples:
  # 3D LUT for Affinity Photo (recommended)
  python {prog_name} --cmap viridis --lut-type 3d --size 64 --out viridis.cube
  
  # 1D LUT (grayscale input -> colored output)
  python {prog_name} --cmap tab20 --lut-type 1d --out tab20.cube
  
  # List available colormaps
  python {prog_name} --list-colormaps
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        prog=prog_name
    )
    p.add_argument("--list-colormaps", action='store_true', help="List available colormaps and exit")
    p.add_argument("--list-format", choices=["simple", "id"], default="simple", 
                   help="Output format for --list-colormaps: 'simple' (tab-separated) or 'id' (Matplotlib_type_name)")
    p.add_argument("--cmap", required=False)
    p.add_argument("--out", required=False, help="Output file: .cube or .png")
    p.add_argument("--size", type=int, default=64, help="LUT size (default 64)")
    p.add_argument("--lut-type", choices=["1d", "3d"], default="1d", help="LUT type: 1d or 3d (default 3d)")
    p.add_argument("--mode", choices=["continuous", "discrete"], default="continuous")
    p.add_argument("--n-colors", type=int, default=None, help="Only for discrete mode")
    p.add_argument("--png-height", type=int, default=1, help="Height for PNG LUT strip")
    p.add_argument("--png-vertical", action="store_true", help="Write vertical LUT strip")
    args = p.parse_args()
    
    # Handle --list-colormaps
    if args.list_colormaps:
        cmaps = list_matplotlib_cmaps()
        if args.list_format == "id":
            for cmap in cmaps:
                ctype = get_matplotlib_cmap_type(cmap)
                print(f"matplotlib_{ctype}_{cmap}")
        else:
            print(f"Available matplotlib colormaps ({len(cmaps)} total):", file=sys.stderr)
            for cmap in cmaps:
                ctype = get_matplotlib_cmap_type(cmap)
                print(f"{cmap}\t{ctype}")
        raise SystemExit(0)
    
    # Validate required args when not listing
    if not args.cmap:
        p.error("--cmap is required")
    if not args.out:
        p.error("--out is required")
    
    return args

# ---------- Matplotlib ----------
def get_mpl_cmap(name: str):
    import matplotlib
    try:
        return matplotlib.colormaps.get_cmap(name)
    except ValueError as e:
        raise SystemExit(f"Matplotlib colormap not found: {name}") from e

def build_lut_mpl(name: str, size: int, mode: str, n_colors: int | None) -> np.ndarray:
    cmap = get_mpl_cmap(name)

    if mode == "continuous":
        t = np.linspace(0.0, 1.0, size, dtype=np.float64)
        rgba = cmap(t)
        return np.asarray(rgba[:, :3], dtype=np.float64)

    # discrete
    native = getattr(cmap, "N", None)
    n = n_colors or (native if isinstance(native, int) and native > 0 else 10)
    t = np.linspace(0.0, 1.0, size, dtype=np.float64)
    idx = np.minimum((t * n).astype(int), n - 1)
    rgb = np.array([cmap(int(i))[:3] for i in idx], dtype=np.float64)
    return rgb

def build_lut_3d_mpl(name: str, size: int, mode: str, n_colors: int | None) -> np.ndarray:
    """Build a 3D LUT using matplotlib colormap applied to luminance.
    
    Returns array of shape (size, size, size, 3) where input RGB is converted
    to luminance, passed through the colormap, and mapped to output RGB.
    """
    cmap = get_mpl_cmap(name)
    lut = np.zeros((size, size, size, 3), dtype=np.float64)
    
    # Create lookup table for colormap
    if mode == "continuous":
        t = np.linspace(0.0, 1.0, size, dtype=np.float64)
        cmap_lut = cmap(t)[:, :3]
    else:
        n = n_colors or getattr(cmap, "N", 10)
        t = np.linspace(0.0, 1.0, size, dtype=np.float64)
        idx = np.minimum((t * n).astype(int), n - 1)
        cmap_lut = np.array([cmap(int(i))[:3] for i in idx])
    
    for r_idx in range(size):
        for g_idx in range(size):
            for b_idx in range(size):
                r = r_idx / (size - 1)
                g = g_idx / (size - 1)
                b = b_idx / (size - 1)
                # Compute luminance (ITU-R BT.709)
                lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
                cmap_idx = int(np.clip(lum * (size - 1), 0, size - 1))
                lut[r_idx, g_idx, b_idx] = cmap_lut[cmap_idx]
    
    return lut

# ---------- Writers ----------
def write_cube_1d(path: str, rgb01: np.ndarray, title: str, cmap_name: str = "") -> None:
    n = rgb01.shape[0]
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {title}\n")
        if cmap_name:
            f.write(f"TITLE \"{cmap_name}\"\n")
        f.write(f"LUT_1D_SIZE {n}\n")
        f.write(f"DOMAIN_MIN 0.0\n")
        f.write(f"DOMAIN_MAX 1.0\n")
        for r, g, b in clamp01(rgb01):
            f.write(f"{r:.6f} {g:.6f} {b:.6f}\n")

def write_cube_3d(path: str, lut_3d: np.ndarray, title: str, cmap_name: str = "") -> None:
    """Write a 3D LUT cube file.
    
    Args:
        path: Output file path
        lut_3d: Array of shape (size, size, size, 3) with RGB values in [0, 1]
        title: Comment title for the LUT
        cmap_name: Colormap name for TITLE metadata
    """
    size = lut_3d.shape[0]
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {title}\n")
        if cmap_name:
            f.write(f"TITLE \"{cmap_name}\"\n")
        f.write(f"LUT_3D_SIZE {size}\n")
        f.write(f"DOMAIN_MIN 0.0 0.0 0.0\n")
        f.write(f"DOMAIN_MAX 1.0 1.0 1.0\n")
        # Iterate: B (inner), G, R (outer)
        for r_idx in range(size):
            for g_idx in range(size):
                for b_idx in range(size):
                    r, g, b = clamp01(lut_3d[r_idx, g_idx, b_idx])
                    f.write(f"{r:.6f} {g:.6f} {b:.6f}\n")

def write_png_strip(path: str, rgb01: np.ndarray, height: int = 1, vertical: bool = False) -> None:
    from PIL import Image
    lut = (clamp01(rgb01) * 255.0 + 0.5).astype(np.uint8)
    n = lut.shape[0]
    if vertical:
        img = np.repeat(lut.reshape(n, 1, 3), height, axis=1)  # (N, H, 3)
    else:
        img = np.repeat(lut.reshape(1, n, 3), height, axis=0)  # (H, N, 3)
    Image.fromarray(img, mode="RGB").save(path)

def main() -> None:
    a = parse_args()
    ext = os.path.splitext(a.out)[1].lower()
    if ext not in (".cube", ".png"):
        raise SystemExit("Output must end in .cube or .png")
    if a.size < 2:
        raise SystemExit("--size must be >= 2")
    
    # For 3D LUTs, size should be reasonable (not too large)
    if a.lut_type == "3d" and a.size > 64:
        print(f"Warning: 3D LUT with size {a.size} is large ({a.size**3:,} entries). Consider --size 16-64.")
    
    if a.lut_type == "1d":
        rgb = build_lut_mpl(a.cmap, a.size, a.mode, a.n_colors)
        
        title = f"matplotlib:{a.cmap} mode={a.mode} size={a.size}"
        if ext == ".cube":
            write_cube_1d(a.out, rgb, title, cmap_name=a.cmap)
        else:
            write_png_strip(a.out, rgb, height=a.png_height, vertical=a.png_vertical)
    else:
        # 3D LUT
        if ext != ".cube":
            raise SystemExit("3D LUT output must be .cube format")
        
        lut_3d = build_lut_3d_mpl(a.cmap, a.size, a.mode, a.n_colors)
        
        title = f"matplotlib:{a.cmap} mode={a.mode} 3D size={a.size}"
        write_cube_3d(a.out, lut_3d, title, cmap_name=a.cmap)

if __name__ == "__main__":
    main()
