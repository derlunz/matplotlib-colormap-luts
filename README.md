# Matplotlib LUTs

This repository contains Look-Up Tables (LUTs) for all colormaps available in [matplotlib](https://matplotlib.org/stable/users/explain/colors/colormaps.html).
 The purpose is to be able to colorize images in the same way you would in code that uses matplotlib, for example in plots and for scientific papers.

The LUTs are available `.cube` format and are compatible with a wide range of software both open source and proprietary such as Gimp, Krita, Blender, G'MIC, Affinity Suite, Adobe Photoshop, Adobe After Effects, etc.

Further this repository provides script to code to generate the LUTs is provided.

![matplotlib-luts-grid](docs/matplotlib-luts-grid.jpg)

## Usage

### Readily generated LUTs

In total 90 colormaps (3 cyclic + 11 diverging + 12 qualitative + 64 sequential) have been created using a cube size of 13, which should provides adequate color fidelity for most practical colormaps,while maintaining reasonable file sizes.

They are available as 3DLUTs under [`luts/Matplotlib_<cmap-kind>_<cmap-name>.cube`](luts/).

* Cyclic (3): `hsv, twilight, twilight_shifted`
* Diverging (11): `BrBG, PiYG, PRGn, PuOr, RdBu, RdGy, RdYlBu, RdYlGn, Spectral, coolwarm, seismic`
* Qualitative (12): `Accent,Dark2,Paired,Pastel1,Pastel2,Set1,Set2,Set3,tab10,tab20,tab20b,tab20c`
* Sequential (64): `afmhot, autumn, berlin, binary, Blues, bone, brg, BuGn, BuPu, bwr, cividis, CMRmap, cool, copper, cubehelix, flag, gist_earth, gist_gray, gist_grey, gist_heat, gist_ncar, gist_rainbow, gist_stern, gist_yarg, gist_yerg, GnBu, gnuplot, gnuplot2, gray, Grays, Greens, grey, Greys, hot, inferno, jet, magma, managua, nipy_spectral, ocean, Oranges, OrRd, pink, plasma, prism, PuBu, PuBuGn, PuRd, Purples, rainbow, RdPu, Reds, spring, summer, terrain, turbo, vanimo, viridis, winter, Wistia, YlGn, YlGnBu, YlOrBr, YlOrRd`


### Generating script

**Dependencies**
This code has been tested under Ubuntu Linux 24.04 and Windows 11 22H2
- python  >= 3.8
- matplotlib >= 3.5.0
- pillow >= 9.0.0
- ffmpeg (for generating the colormap grid visualization)

To install dependencies of this repository

```
$ python -m venv env
$ source env/bin/activate
$ pip install -e .

# Test the tool
$ create-matplotlib-lut --help
```

**Generating LUT files and applied examples**

Generate all matplotlib LUTs using `make`. You can adjust the number LUT size by changing the `LUT_SIZE` variable (default 32) in the [Makefile](Makefile).
```
$ make luts ; make -j grid
```

Generating an individual LUT with custom settings can be done using:

```
$ python create_matplotlib_lut.py --help
usage: create_matplotlib_lut.py [-h] [--list-colormaps] [--list-format {simple,id}] [--cmap CMAP] [--out OUT] [--size SIZE] [--lut-type {1d,3d}] [--mode {continuous,discrete}] [--n-colors N_COLORS] [--png-height PNG_HEIGHT] [--png-vertical]

Create 1D or 3D LUTs from Matplotlib colormaps.

options:
  -h, --help            show this help message and exit
  --list-colormaps      List available colormaps and exit
  --list-format {simple,id}
                        Output format for --list-colormaps: 'simple' (tab-separated) or 'id' (Matplotlib_type_name)
  --cmap CMAP
  --out OUT             Output file: .cube or .png
  --size SIZE           LUT size (default 64)
  --lut-type {1d,3d}    LUT type: 1d or 3d (default 3d)
  --mode {continuous,discrete}
  --n-colors N_COLORS   Only for discrete mode
  --png-height PNG_HEIGHT
                        Height for PNG LUT strip
  --png-vertical        Write vertical LUT strip

Examples:
  # 3D LUT for Affinity Photo (recommended)
  python create_matplotlib_lut.py --cmap viridis --lut-type 3d --size 64 --out viridis.cube

  # 1D LUT (grayscale input -> colored output)
  python create_matplotlib_lut.py --cmap tab20 --lut-type 1d --out tab20.cube

  # List available colormaps
  python create_matplotlib_lut.py --list-colormaps
```

# Related projects

Some LUT related generators projects:
- [myLUT](https://github.com/profmitchell/myLUT) is a browser based tool to create LUTs from images.
- [LUT-Maker](https://steveseguin.github.io/LUT-maker/) is a browser based utility to create color targets and LUTs for OBS.
- The [opencolorio](https://opencolorio.readthedocs.io/en/latest/tutorials/baking_luts.html) software suite contains some advanced commandline tools to create and manipulating LUTs.
- A number of Free Film LUTs can be found in [G'MIC Film LUT Collection](https://github.com/YahiaAngelo/Film-Luts/tree/main) repository.

# Contributing

If you have suggestions on how to improve this repository, contributions are welcome! Please feel free to submit a pull request or open an issue to discuss your ideas.

# License

The colormaps used to generate LUTs in this repository are subject to matplotlibs licensing terms available in the [matplotlib](https://github.com/matplotlib) software repository.

Code and Data within this repository is licensed unter MIT License as available in the [LICENSE](LICENSE) file.