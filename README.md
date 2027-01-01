简体中文 | [English](README.md)

# Electric Scooter License Plate Recognition

![Python](https://img.shields.io/badge/Python-3.x-blue)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-green)
![OCR](https://img.shields.io/badge/OCR-PaddleOCR-orange)

An automatic license-plate recognition system for electric scooters built on **OpenCV + PaddleOCR**, covering the full pipeline of "image preprocessing → plate localization → perspective correction → OCR". It extracts plate numbers reliably even under light rain / snow / fog interference.

---

## Overview

| Stage | What it does |
|---|---|
| Image preprocessing | Denoising, grayscale conversion, adaptive binarization, morphological operations |
| Plate localization | Canny edges + contour filtering (aspect ratio / area) |
| Image correction | Perspective transform, fixed 1400×900 output |
| Character recognition | PaddleOCR (`lang='en'`, with orientation detection) |

Tech stack: **Python · OpenCV · NumPy · PaddleOCR**

---

## System Architecture

### Core class: `ImagePreprocessor`

| Method | Responsibility |
|---|---|
| `denoise_image()` | One-of-four denoising (gaussian / median / bilateral / nlmeans) |
| `gray_converter()` | BGR → Gray |
| `binarize_image()` | Adaptive-threshold binarization |
| `morph_image()` | Open / close operations, adjustable kernel size |
| `locate_license_plate()` | Returns plate ROI + four-point box |
| `perspective_transformation()` | Perspective correction |
| `recognize_with_paddleocr()` | OCR recognition + result filtering |

### Main pipeline (Mermaid)

```mermaid
flowchart LR
    A[Input image] --> B[Denoise]
    B --> C[Grayscale]
    C --> D[Adaptive binarization]
    D --> E[Morphology]
    E --> F[Plate localization]
    F --> G[Perspective correction]
    G --> H[PaddleOCR]
    H --> I[Plate number + confidence]
```

> 💡 The original pseudocode (LaTeX `algorithmic`) has been converted into the flowchart above; see `report.tex` for the original.

---

## Project Structure

```text
.
├── main.py                 # Main pipeline entry
├── output/                 # Intermediate results per stage (auto-generated)
│   ├── denoise_*.jpg
│   ├── gray_*.jpg
│   ├── binarize_*.jpg
│   ├── morph_*.jpg
│   ├── cut_*.jpg
│   └── change_*.jpg
└── README.md
```

---

## Parameter Guide

### Choosing a denoising method

| Method | Best for | Cost |
|---|---|---|
| `gaussian` | General Gaussian noise | Slightly blurs edges |
| `median` | Salt-and-pepper noise | — |
| `bilateral` | **Default recommendation**, edge-preserving | Slower |
| `nlmeans` | Heavy noise, quality-first | Slowest |

### Morphological kernel `size`

- Too small → incomplete denoising
- Too large → characters stick together (**8–12 recommended**)

---

## Technical Details

### Plate localization

1. Canny edge detection
2. `findContours` + minimum bounding rectangle
3. Filters:
   - Aspect ratio **1.5 – 3**
   - Area **> 30000 px²**
4. Convex-hull quadrilateral validation

### Perspective correction

- Automatically detects long-edge orientation (horizontal / vertical)
- `cv2.getPerspectiveTransform`
- Fixed **1400 × 900** output

### OCR configuration

```python
PaddleOCR(
    use_textline_orientation=True,  # orientation detection
    lang='en'                       # alphanumeric model suffices for plates
)
```

---

## Output

Files under `./output/` are prefixed by stage:

| Prefix | Meaning |
|---|---|
| `denoise_` | Denoised |
| `gray_` | Grayscale |
| `binarize_` | Binarized |
| `morph_` | Morphology |
| `cut_` | Localized crop |
| `change_` | After perspective correction |

---

## Dependencies

```txt
opencv-python>=4.8
numpy
paddlepaddle          # CPU build is enough
paddleocr>=2.7
matplotlib            # optional, for visualization
```

> ⚠️ Paddle packages install slowly; install `paddlepaddle` before `paddleocr` to avoid version mismatches.

---

## Notes

- Avoid images where the plate occupies a very small area (accuracy drops below a 100×30 region)
- Strong glare / severe tilt can still break perspective correction; shoot as head-on as possible
- Tested usable in foggy conditions, but **dense fog + motion blur** combined will fail — a known limitation

---

## Sample Results

The system recognizes plates under light rain / snow / fog interference:

| Sample | Result | Confidence |
|---|---|---|
| Image 1 | PV1611 | 1.00 |
| Image 2 | DH1671 | 0.96 |
| Image 3 | A37612 | 0.94 |
| Image 4 | GZ7025 | 1.00 |
| Image 5 | 740939 | 1.00 |
| Image 6 | GV5063 | 1.00 |

<details>
<summary>🖼️ Before / after comparison</summary>

| Before | After (corrected + OCR region) |
|---|---|
| !222.png | !111.png |

</details>

---

## Future Improvements

- [ ] **Multi-plate support**: currently a single ROI; extend `locate_*` to return a list
- [ ] **Post-OCR validation**: plate-number regex (e.g. 粤A·xxxxx) to filter misreads
- [ ] **Edge deployment**: port to Android / Raspberry Pi via Paddle Lite
- [ ] **YOLO-based localization**: contour + aspect ratio misses plates in complex backgrounds; a detection model could replace it

---

## References

1. Bilibili. Electric scooter license plate recognition tutorial. https://bilibili.com
2. 51CTO. OpenCV plate recognition and perspective correction. https://51cto.com
