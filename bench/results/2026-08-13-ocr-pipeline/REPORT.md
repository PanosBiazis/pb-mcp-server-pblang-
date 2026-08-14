# PBLang OCR pipeline benchmark

Date: 2026-08-13

This slice replaces eleven OCR planning responses with real bounded behavior.
The semantic contract executes Tesseract, `pdfinfo`, and `pdftocairo` through
descriptor-held PBLang process supervision. It uses generated fixtures only;
the test does not capture the operator screen or clipboard.

## Verification

- Focused release matrix: 1/1 passed.
- Matrix duration: 12,780.139 ms.
- Peak sampled process-group RSS: 133,016 KiB.
- Worker address-space cap: 768 MiB.
- OCR/PDF subprocess cap: 512 MiB.
- No timeout or output truncation.
- Functional parity after publication: 515/556 complete, 41 plan-only.

## Native preprocessing benchmark

Input: 128x64 RGBA image, 8,192 pixels, one warm-up, nine measured samples.

| Operation | Median | p95 |
|---|---:|---:|
| Threshold | 50.012 ms/op | 52.377 ms/op |
| 3x3 median despeckle | 205.943 ms | 213.137 ms |

These are PBLang-native measurements on this host, not cross-language claims.
Median despeckle remains a performance debt because the bounded implementation
sorts up to nine channel values per pixel. A future optimization must preserve
the exact output and be supported by before/after measurements.

## Bounds

- Image input: 4 MiB source, 16 MiB canonical PNG.
- OCR output: 1 MiB and at most 10,000 typed words/regions.
- Batch: 1..32 images.
- PDF: 4 MiB, at most 32 pages per call and 10,000 pages in metadata.
- Language: 2..32 ASCII alphanumeric/underscore/plus/minus characters.

Non-Linux process-backed OCR remains fail-closed until equivalent
descriptor-held process backends exist. The pure PBLang preprocessing pipeline
does not require Tesseract or Poppler.
