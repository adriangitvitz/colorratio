#!/usr/bin/env python3

import math
import argparse
import re
import json


class ColorRatio:
    def _hex_to_rgb(self, hex_color):
        hex_color = hex_color.lstrip("#")
        return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))

    def _rgb_to_xyz(self, rgb):
        r, g, b = [x / 255.0 for x in rgb]

        r = r / 12.92 if r <= 0.04045 else ((r + 0.055) / 1.055) ** 2.4
        g = g / 12.92 if g <= 0.04045 else ((g + 0.055) / 1.055) ** 2.4
        b = b / 12.92 if b <= 0.04045 else ((b + 0.055) / 1.055) ** 2.4

        x = r * 0.4124564 + g * 0.3575761 + b * 0.1804375
        y = r * 0.2126729 + g * 0.7151522 + b * 0.0721750
        z = r * 0.0193339 + g * 0.1191920 + b * 0.9503041

        return (x, y, z)

    def _xyz_to_lab(self, xyz):
        x, y, z = xyz

        xn, yn, zn = 0.95047, 1.0, 1.08883

        x, y, z = [v / r for v, r in zip(xyz, (xn, yn, zn))]

        fx = x ** (1 / 3) if x > 0.008856 else (7.787 * x) + (16 / 116)
        fy = y ** (1 / 3) if y > 0.008856 else (7.787 * y) + (16 / 116)
        fz = z ** (1 / 3) if z > 0.008856 else (7.787 * z) + (16 / 116)

        l = max(0, 116 * fy - 16)
        a = 500 * (fx - fy)
        b = 200 * (fy - fz)

        return (l, a, b)

    def _lab_to_lch(self, lab):
        l, a, b = lab

        c = math.sqrt(a**2 + b**2)
        h = math.atan2(b, a) * 180 / math.pi

        if h < 0:
            h += 360

        return (l, c, h)

    def _lch_to_lab(self, lch):
        l, c, h = lch

        h_rad = h * math.pi / 180

        a = c * math.cos(h_rad)
        b = c * math.sin(h_rad)

        return (l, a, b)

    def _lab_to_xyz(self, lab):
        l, a, b = lab

        xn, yn, zn = 0.95047, 1.0, 1.08883

        fy = (l + 16) / 116
        fx = a / 500 + fy
        fz = fy - b / 200

        x = xn * (fx**3 if fx**3 > 0.008856 else (fx - 16 / 116) / 7.787)
        y = yn * (fy**3 if fy**3 > 0.008856 else (fy - 16 / 116) / 7.787)
        z = zn * (fz**3 if fz**3 > 0.008856 else (fz - 16 / 116) / 7.787)

        return (x, y, z)

    def _xyz_to_rgb(self, xyz):
        x, y, z = xyz

        r = x * 3.2404542 + y * -1.5371385 + z * -0.4985314
        g = x * -0.9692660 + y * 1.8760108 + z * 0.0415560
        b = x * 0.0556434 + y * -0.2040259 + z * 1.0572252

        r = 12.92 * r if r <= 0.0031308 else 1.055 * (r ** (1 / 2.4)) - 0.055
        g = 12.92 * g if g <= 0.0031308 else 1.055 * (g ** (1 / 2.4)) - 0.055
        b = 12.92 * b if b <= 0.0031308 else 1.055 * (b ** (1 / 2.4)) - 0.055

        r = max(0, min(1, r)) * 255
        g = max(0, min(1, g)) * 255
        b = max(0, min(1, b)) * 255

        return (round(r), round(g), round(b))

    def _adjust_lightness(self, hex_color, factor):
        rgb = self._hex_to_rgb(hex_color)
        xyz = self._rgb_to_xyz(rgb)
        lab = self._xyz_to_lab(xyz)
        l, c, h = self._lab_to_lch(lab)

        new_l = max(0, min(100, l * factor))

        lab = self._lch_to_lab((new_l, c, h))
        xyz = self._lab_to_xyz(lab)
        rgb = self._xyz_to_rgb(xyz)

        return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"

    def calculate_luminance(self, hex_color):
        r, g, b = self._hex_to_rgb(hex_color)

        r /= 255.0
        g /= 255.0
        b /= 255.0

        r = r / 12.92 if r <= 0.04045 else ((r + 0.055) / 1.055) ** 2.4
        g = g / 12.92 if g <= 0.04045 else ((g + 0.055) / 1.055) ** 2.4
        b = b / 12.92 if b <= 0.04045 else ((b + 0.055) / 1.055) ** 2.4

        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    def calculate_contrast_ratio(self, color1, color2):
        luminance1 = self.calculate_luminance(color1)
        luminance2 = self.calculate_luminance(color2)

        return (max(luminance1, luminance2) + 0.05) / (
            min(luminance1, luminance2) + 0.05
        )

    def generate_suitable_variations(self, original_color, background_color, min_ratio=7.0, max_ratio=8.6, max_attempts=50):
        variations = []

        rgb = self._hex_to_rgb(original_color)
        xyz = self._rgb_to_xyz(rgb)
        lab = self._xyz_to_lab(xyz)
        l, c, h = self._lab_to_lch(lab)

        original_ratio = self.calculate_contrast_ratio(original_color, background_color)

        if min_ratio <= original_ratio <= max_ratio:
            return [original_color]

        lightness_adjustments = []
        if original_ratio < min_ratio:
            if self.calculate_luminance(original_color) > self.calculate_luminance(background_color):
                lightness_adjustments = [i * 0.05 for i in range(1, 21)]
            else:
                lightness_adjustments = [-i * 0.05 for i in range(1, 21)]
        else:
            if self.calculate_luminance(original_color) > self.calculate_luminance(background_color):
                lightness_adjustments = [-i * 0.02 for i in range(1, 26)]
            else:
                lightness_adjustments = [i * 0.02 for i in range(1, 26)]

        for adjustment in lightness_adjustments:
            if len(variations) >= max_attempts:
                break

            new_l = max(0, min(100, l + adjustment * 100))
            new_lab = self._lch_to_lab((new_l, c, h))
            new_xyz = self._lab_to_xyz(new_lab)
            new_rgb = self._xyz_to_rgb(new_xyz)

            new_hex = f"#{new_rgb[0]:02x}{new_rgb[1]:02x}{new_rgb[2]:02x}"
            new_ratio = self.calculate_contrast_ratio(new_hex, background_color)

            if min_ratio <= new_ratio <= max_ratio:
                variations.append({
                    'color': new_hex,
                    'ratio': new_ratio,
                    'lightness_adjustment': adjustment
                })

        saturation_adjustments = [-0.1, -0.2, 0.1, 0.2]
        for sat_adj in saturation_adjustments:
            if len(variations) >= max_attempts:
                break

            for light_adj in lightness_adjustments[:10]:
                if len(variations) >= max_attempts:
                    break

                new_l = max(0, min(100, l + light_adj * 100))
                new_c = max(0, c * (1 + sat_adj))
                new_lab = self._lch_to_lab((new_l, new_c, h))
                new_xyz = self._lab_to_xyz(new_lab)
                new_rgb = self._xyz_to_rgb(new_xyz)

                new_hex = f"#{new_rgb[0]:02x}{new_rgb[1]:02x}{new_rgb[2]:02x}"
                new_ratio = self.calculate_contrast_ratio(new_hex, background_color)

                if min_ratio <= new_ratio <= max_ratio:
                    variations.append({
                        'color': new_hex,
                        'ratio': new_ratio,
                        'lightness_adjustment': light_adj,
                        'saturation_adjustment': sat_adj
                    })

        variations.sort(key=lambda x: abs(x['ratio'] - original_ratio))

        return variations[:10]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        prog="coloratio",
        description="Calculate contrast ratio based on background color",
    )
    parser.add_argument("--background", help="Hex background color", required=True)
    parser.add_argument(
        "--original", help="Original color to compare contrast", required=False
    )
    parser.add_argument(
        "--target", help="Target color as an alternative to the original"
    )
    parser.add_argument(
        "--generate-variations",
        action="store_true",
        help="Generate color variations if original color is not suitable"
    )
    parser.add_argument(
            "--file",
            help="File to retrieve HEX colors"
    )

    args = parser.parse_args()

    max_ratio_threshold = 8.6  # This could be changed but not greater than 12
    min_ratio_threshold = 7.0
    contrast = ColorRatio()
    
    if args.file:
        pattern = r"(?<!\w)#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})\b"
        colors = []
        with open(args.file, encoding="utf-8") as f:
            for line in f:
                line = line.rstrip("\n")
                m = re.search(pattern, line)
                if m:
                    colors.append(m.group())

        not_suitable = []
        for color in colors:
            original_contrast = contrast.calculate_contrast_ratio(
                color, args.background
            )

            if not (min_ratio_threshold <= original_contrast <= max_ratio_threshold) and original_contrast < 4.5:
                variations = contrast.generate_suitable_variations(
                    color, args.background, min_ratio_threshold, max_ratio_threshold
                )
                not_suitable.append({
                        "color": color,
                        "contrast": round(original_contrast, ndigits=2),
                        "variations": variations
                    })
        with open("variations.json", "w") as f:
            json.dump(not_suitable, f, indent=4)
    else:
        original_contrast = contrast.calculate_contrast_ratio(
            args.original, args.background
        )

        print(f"Original Color: {args.original}\n")
        print(
            f"Contrast Ratio with Background ( {args.original} ): {original_contrast:.2f}:1"
        )
        print(
            f"Suitable: {'YES' if min_ratio_threshold <= original_contrast <= max_ratio_threshold else 'NO'}\n"
        )

        if args.target:
            target_contrast = contrast.calculate_contrast_ratio(
                args.target, args.background
            )
            print(
                f"Contrast Ratio with Background ( {args.target} ): {target_contrast:.2f}:1"
            )
            print(
                f"Suitable: {'YES' if min_ratio_threshold <= target_contrast <= max_ratio_threshold else 'NO'}\n"
            )

        if args.generate_variations:
            if not (min_ratio_threshold <= original_contrast <= max_ratio_threshold):
                print("Generating suitable color variations...\n")
                variations = contrast.generate_suitable_variations(
                    args.original, args.background, min_ratio_threshold, max_ratio_threshold
                )

                if variations:
                    print("Suggested Color Variations:")
                    for i, variation in enumerate(variations, 1):
                        print(f"{i:2d}. {variation['color']} (Ratio: {variation['ratio']:.2f}:1)")
                        if 'saturation_adjustment' in variation:
                            print(f"     Lightness: {variation['lightness_adjustment']:+.2f}, Saturation: {variation['saturation_adjustment']:+.2f}")
                        else:
                            print(f"     Lightness adjustment: {variation['lightness_adjustment']:+.2f}")
                    print()
                else:
                    print("No suitable variations found within the specified contrast range.\n")
            else:
                print("Original color already meets contrast requirements. No variations needed.\n")
