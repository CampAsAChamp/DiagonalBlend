#!/usr/bin/env python3
"""
Diagonal Image Blending Script
Blends two images together along a diagonal line with a smooth gradient transition.
"""

from PIL import Image
import os


def diagonal_stitch_gradient(img1_path, img2_path, output_path, blend_width=100, direction='tl-br'):
    """
    Stitch two images together along a diagonal line with gradient blending.

    Args:
        img1_path: Path to first image (will be in top-left by default)
        img2_path: Path to second image (will be in bottom-right by default)
        output_path: Path to save the blended result
        blend_width: Width of the gradient blend zone in pixels (default: 100)
        direction: 'tl-br' (top-left to bottom-right) or 'tr-bl' (top-right to bottom-left)
    """
    print(f"Loading images...")
    img1 = Image.open(img1_path)
    img2 = Image.open(img2_path)

    # Resize img2 to match img1's dimensions
    if img1.size != img2.size:
        print(f"Resizing image 2 from {img2.size} to {img1.size}")
        img2 = img2.resize(img1.size, Image.Resampling.LANCZOS)

    width, height = img1.size
    print(f"Working with {width}x{height} images")

    # Convert to RGBA if needed (for better blending)
    if img1.mode != 'RGBA':
        img1 = img1.convert('RGBA')
    if img2.mode != 'RGBA':
        img2 = img2.convert('RGBA')

    # Create gradient mask
    print(f"Creating diagonal gradient mask with blend width: {blend_width}px")
    mask = Image.new('L', (width, height), 0)
    pixels = mask.load()

    for x in range(width):
        for y in range(height):
            if direction == 'tl-br':
                # Top-left to bottom-right diagonal
                diagonal_y = height * x / width
                distance = y - diagonal_y
            else:  # tr-bl
                # Top-right to bottom-left diagonal
                diagonal_y = height * (1 - x / width)
                distance = y - diagonal_y

            # Create gradient blend
            if distance < -blend_width/2:
                # Fully img1
                pixels[x, y] = 255
            elif distance > blend_width/2:
                # Fully img2
                pixels[x, y] = 0
            else:
                # Gradient zone - smooth transition
                alpha = int(255 * (0.5 - distance/blend_width))
                pixels[x, y] = max(0, min(255, alpha))

    # Composite images
    print("Blending images...")
    result = Image.composite(img1, img2, mask)

    # Convert back to RGB for saving as JPEG
    if output_path.lower().endswith(('.jpg', '.jpeg')):
        result = result.convert('RGB')

    print(f"Saving result to: {output_path}")
    result.save(output_path, quality=95)
    print("✓ Done!")

    return result


if __name__ == "__main__":
    # Configuration
    img1_path = os.path.expanduser("~/Downloads/SCR-20260104-spcz.jpeg")
    img2_path = os.path.expanduser("~/Downloads/SCR-20260104-spar.jpeg")
    output_dir = os.path.expanduser("~/Downloads")

    # Blend parameters
    # Width of gradient transition (adjust for sharper/softer blend)
    blend_width = 150

    # Define all directions to generate
    directions = {
        'tl-br': 'top-left to bottom-right',
        'tr-bl': 'top-right to bottom-left'
    }

    print("=" * 60)
    print("Diagonal Image Blending - All Directions")
    print("=" * 60)
    print(f"Image 1 (dark mode): {img1_path}")
    print(f"Image 2 (light mode): {img2_path}")
    print(f"Blend width: {blend_width}px")
    print(f"Generating {len(directions)} variations...")
    print("=" * 60)

    # Generate all variations
    output_files = []
    for direction_code, direction_name in directions.items():
        output_path = os.path.join(
            output_dir, f"blended_diagonal_{direction_code}.jpg")

        print(f"\n[{direction_code}] Creating {direction_name} blend...")
        diagonal_stitch_gradient(img1_path, img2_path,
                                 output_path, blend_width, direction_code)
        output_files.append(output_path)

    print("\n" + "=" * 60)
    print("✓ All diagonal blends completed!")
    print("=" * 60)
    print("Generated files:")
    for i, file_path in enumerate(output_files, 1):
        print(f"  {i}. {file_path}")
