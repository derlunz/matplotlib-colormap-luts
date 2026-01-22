#!/usr/bin/env python3
"""Create a grid/montage image from a directory of images using Pillow."""

import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def create_grid(input_dir: str, output_file: str, cols: int = 4, spacing: int = 2):
    """Create a grid image from all PNG files in input_dir.
    
    Args:
        input_dir: Directory containing PNG images
        output_file: Path to save the grid image
        cols: Number of columns in the grid
        spacing: Pixels between images
    """
    input_path = Path(input_dir)
    
    # Find all JPG or PNG files (we assume only one of those type exist)
    images_png = list(sorted(input_path.glob("*.png")))
    images_jpg = list(sorted(input_path.glob("*.jpg")))
    images = images_png if images_png else images_jpg
    if not images:
        print(f"Error: No image files found in {input_dir}")
        return False
    
    print(f"Found {len(images)} images")
    
    # Load images
    img_objects = []
    img_size = None
    for img_path in images:
        try:
            img = Image.open(img_path)
            if img_size is None:
                img_size = img.size
            elif img.size != img_size:
                # Resize to match first image
                img = img.resize(img_size)
            img_objects.append((img, img_path.stem))
        except Exception as e:
            print(f"Warning: Failed to load {img_path}: {e}")
    
    if not img_objects:
        print("Error: No images loaded")
        return False
    
    img_width, img_height = img_size
    rows = (len(img_objects) + cols - 1) // cols
    
    # Calculate grid dimensions
    total_width = cols * img_width + (cols + 1) * spacing
    total_height = rows * img_height + (rows + 1) * spacing
    
    # Cap maximum dimensions at 4096x4096
    max_dimension = 4096
    scale_factor = 1.0
    if total_width > max_dimension or total_height > max_dimension:
        scale_factor = min(max_dimension / total_width, max_dimension / total_height)
        print(f"Scaling grid by {scale_factor:.2%} to fit within {max_dimension}x{max_dimension}")
        
        # Scale down image size
        img_width = int(img_width * scale_factor)
        img_height = int(img_height * scale_factor)
        spacing = int(spacing * scale_factor)
        
        # Recalculate dimensions
        total_width = cols * img_width + (cols + 1) * spacing
        total_height = rows * img_height + (rows + 1) * spacing
        
        # Scale all loaded images
        img_objects = [(img.resize((img_width, img_height)), label) for img, label in img_objects]
    
    # Create grid
    grid = Image.new("RGB", (total_width, total_height), color=(255, 255, 255))
    draw = ImageDraw.Draw(grid)
    
    # Try to use a default font, fall back to default if not available
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except (OSError, IOError):
        font = ImageFont.load_default()
    
    # Place images in grid
    for idx, (img, label) in enumerate(img_objects):
        row = idx // cols
        col = idx % cols
        
        x = col * img_width + (col + 1) * spacing
        y = row * img_height + (row + 1) * spacing
        
        # Paste image
        grid.paste(img, (x, y))
        
        # Draw label overlaid on bottom-left of image with semi-transparent background
        # Create a copy of the image to draw on
        img_with_label = img.copy()
        img_draw = ImageDraw.Draw(img_with_label, 'RGBA')
        
        # Get text bounding box for background sizing
        bbox = img_draw.textbbox((0, 0), label, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Draw semi-transparent background
        label_x, label_y = 4, 4
        bg_padding = 2
        img_draw.rectangle(
            [(label_x - bg_padding, label_y - bg_padding),
             (label_x + text_width + bg_padding, label_y + text_height + bg_padding)],
            fill=(0, 0, 0, 180)  # Black with 70% opacity
        )
        
        # Draw text
        img_draw.text((label_x, label_y), label, fill=(255, 255, 255, 255), font=font)
        
        # Paste image with label back to grid
        grid.paste(img_with_label, (x, y))
    
    # Save grid
    grid.save(output_file)
    print(f"Grid image created: {output_file}")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(f"Usage: {sys.argv[0]} <input_dir> <output_file> [cols] [spacing]")
        sys.exit(1)
    
    input_dir = sys.argv[1]
    output_file = sys.argv[2]
    spacing = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    
    # If cols not provided, calculate for square-ish grid
    if len(sys.argv) > 3:
        cols = int(sys.argv[3])
    else:
        img_list = list(Path(input_dir).glob("*.png"))
        img_list.extend(list(Path(input_dir).glob("*.jpg")))
        num_images = len(img_list)
        cols = int(num_images ** 0.5)
    
    success = create_grid(input_dir, output_file, cols, spacing)
sys.exit(0 if success else 1)
