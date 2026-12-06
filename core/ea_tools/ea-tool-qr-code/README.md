# QR Code

Generates QR/barcode images from text and optionally decodes QR codes from an image.

## What it does

A QR-code generator and reader with three actions:

- **generate** — create a raster QR code as PNG/JPG/BMP from a text payload.
- **generate_svg** — create a scalable vector (SVG) QR code.
- **read** — decode a QR code or barcode from an existing image and return the scanned payload.

## How to use

Call `qr_code` with the `action` and `text` (for generate/generate_svg) or `image_path` (for read). Use `generate` for raster output, `generate_svg` for scalable vector output, and `read` to extract a payload from a scanned code.

## Configuration

Optional dependency group `all`: `qrcode>=7`, `Pillow`, `pyzbar>=0.1`.

## Requirements

Bundled with Encre Agent; `qrcode` + `Pillow` (for generate) and `pyzbar` (for read) must be installed.
