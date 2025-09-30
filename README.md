# Coloratio

A Python tool for calculating color contrast ratios and generating accessible color variations that meet WCAG contrast requirements.

## Overview

Coloratio helps designers and developers ensure their color choices meet accessibility standards by calculating contrast ratios between foreground and background colors. It can also generate suitable color variations when the original colors don't meet the required contrast thresholds.

## Features

- Calculate contrast ratios between two colors using WCAG 2.0 guidelines
- Generate color variations that meet specific contrast ratio requirements (default: 7.0 to 8.6)
- Process multiple colors from a file and generate variations for unsuitable colors
- Color space conversions (RGB, XYZ, LAB, LCH) for perceptually accurate color adjustments
- Adjusts lightness and saturation while preserving hue to maintain color identity

## Requirements

- Python 3.x
- No external dependencies (uses only standard library modules)

## Usage

### Calculate Contrast Ratio

Compare a single foreground color against a background:

```bash
./main.py --background "#000000" --original "#ff5733"
```

### Compare Original and Target Colors

Compare both an original and alternative color against a background:

```bash
./main.py --background "#ffffff" --original "#3498db" --target "#2980b9"
```

### Generate Color Variations

Automatically generate suitable color variations if the original color doesn't meet contrast requirements:

```bash
./main.py --background "#000000" --original "#ff5733" --generate-variations
```

### Process Colors from File

Extract hex colors from a file and generate variations for colors with poor contrast:

```bash
./main.py --background "#000000" --file colors.txt
```

This will create a `variations.json` file containing unsuitable colors and their suggested variations.

## Command Line Arguments

- `--background` (required): Background color in hex format (e.g., `#ffffff`)
- `--original`: Original foreground color to check contrast
- `--target`: Alternative color to compare (used with `--original`)
- `--generate-variations`: Generate suitable color variations for unsuitable colors
- `--file`: Path to file containing hex colors to process

## Contrast Ratio Thresholds

The tool uses the following default thresholds:

- Minimum contrast ratio: 7.0:1 (WCAG AAA standard for normal text)
- Maximum contrast ratio: 8.6:1
- Colors with contrast ratios below 4.5:1 are considered unsuitable and will generate variations

## Output

### Single Color Mode

Displays the contrast ratio and whether it meets the suitability requirements. If `--generate-variations` is used, shows up to 10 suggested color variations with their contrast ratios and adjustment details.

### File Processing Mode

Creates a `variations.json` file containing:
- Original unsuitable colors
- Their contrast ratios
- Up to 10 suggested variations for each color
- Lightness and saturation adjustment details

## How It Works

Coloratio uses perceptually uniform color spaces (LAB and LCH) to adjust colors in a way that appears natural to the human eye:

1. Converts hex colors to RGB, then to XYZ, LAB, and finally LCH color space
2. Adjusts lightness (L) and optionally chroma (C) while preserving hue (H)
3. Converts back through the color spaces to generate a new hex color
4. Calculates contrast ratios using WCAG 2.0 relative luminance formula
5. Returns variations that fall within the target contrast range

## Example

```bash
$ ./main.py --background "#1e1e1e" --original "#ff6b6b" --generate-variations

Original Color: #ff6b6b

Contrast Ratio with Background ( #ff6b6b ): 4.23:1
Suitable: NO

Generating suitable color variations...

Suggested Color Variations:
 1. #ff9393 (Ratio: 7.12:1)
     Lightness adjustment: +0.15
 2. #ff9999 (Ratio: 7.45:1)
     Lightness adjustment: +0.20
 3. #ffa0a0 (Ratio: 7.89:1)
     Lightness adjustment: +0.25
```

## License

This project is provided as-is for accessibility-focused color manipulation.
