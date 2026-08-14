# Native PBLang EXIF benchmark

Date: 2026-08-13

## Scope

This benchmark measures the bounded PBLang TIFF/JPEG EXIF parser separately
from the complete `image_extract_exif` MCP file path. The latter includes a
same-inode, descriptor-held project read and mandatory sensitive metadata
redaction. It does not execute an external program and is not presented as a
comparison with ExifTool or another language.

## Environment

- OS: Linux 7.0.0-28-generic x86-64
- CPU: Intel Core i7-1195G7, 4 cores / 8 threads
- Runtime SHA-256: `3f5c6d8847a750803f6a053087f5904c3358b114207dcc8169c6a1fc2512348e`
- Runtime size: 33,226,888 bytes
- Samples: 20 warm samples after two warm-up batches
- Parser batch: 1,000 operations per sample
- Full file batch: 100 operations per sample

## Results

| Path | Median per operation | p95 per operation | CV | Stability |
|---|---:|---:|---:|---|
| Pure PBLang EXIF parser | 41.016 us | 42.778 us | 3.60% | excellent |
| Confined `image_extract_exif` file call | 150.872 us | 166.111 us | 6.37% | stable |

Every timed batch verifies decoded values and privacy redaction. The parser
accepts bounded TIFF and JPEG APP1 structures, rejects malformed offsets,
cycles and duplicate EXIF segments, and redacts GPS, timestamps, free-text
identity fields, owner/copyright, serial/unique identifiers and undefined
vendor payloads. HEIF/AVIF EXIF boxes and XMP payload parsing are outside this
measured implementation and remain explicit limitations.
