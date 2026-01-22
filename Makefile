# Makefile for LUT Generation

# Default LUT size. Change this variable to (can be overridden)
LUT_SIZE ?= 13

.PHONY: luts clean list-colormaps

# Generate all matplotlib colormaps as 3D LUTs
luts: 
	@mkdir -p luts
	@echo "Generating all matplotlib colormaps as 3D LUTs of size $(LUT_SIZE)..."
	@python create_matplotlib_lut.py --list-colormaps --list-format id 2>/dev/null | while read id; do \
	  cmap=$$(echo "$$id" | cut -d_ -f3-); \
	  type=$$(echo "$$id" | cut -d_ -f2); \
	  filepath="luts/Matplotlib_$${type}_$${cmap}.cube"; \
	  if [ ! -f "$$filepath" ]; then \
	    echo "Creating $$filepath..."; \
	    python create_matplotlib_lut.py --cmap "$$cmap" --lut-type 3d --size $(LUT_SIZE) --out "$$filepath" || echo "Failed: $$cmap"; \
	  else \
	    echo "Exists: $$filepath"; \
	  fi; \
	done
	@echo "Done! Generated colormaps in luts/ directory"

# Show available colormaps
list-colormaps:
	@python create_matplotlib_lut.py --list-colormaps 2>/dev/null


luts-all-examples: $(patsubst luts/%.cube,luts-example/%.jpg, $(wildcard luts/*.cube))
	@echo "Generated all LUT examples"

# Apply all LUTs to test image (requires ffmpeg)
luts-example/%.jpg: luts/%.cube
	@mkdir -p luts-example
	@if [ ! -f "docs/test-image.png" ]; then \
	  echo "Error: docs/test-image.png not found"; \
	  exit 1; \
	fi
	@basename=$$(basename "$<" .cube); \
	echo "applying LUT $$basename..."; \
	ffmpeg -i docs/test-image.png -vf lut3d="$<":interp=tetrahedral -y "$@" 2>/dev/null || echo "Failed to apply $$basename"

# Create a grid image from all test LUTs (requires Pillow)
grid: docs/matplotlib-luts-grid.jpg

docs/matplotlib-luts-grid.jpg: luts-all-examples
	@echo "Creating grid image from example images..."
	@python create_grid.py luts-example $@
	@echo "Grid image created: $@"


# Clean grid image
clean-test-luts-grid:
	@rm -f docs/matplotlib-luts-grid.jpg
	@echo "Cleaned grid image"

# Clean LUT files
clean-luts:
	@rm -rf luts/*.cube
	@echo "Cleaned LUT files"

# Clean test LUT images
clean-examples:
	@rm -rf luts-example/*.jpg
	@echo "Cleaned test LUT images"

clean: clean-luts clean-examples clean-test-luts-grid
	@echo "Cleaned all generated files"