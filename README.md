# blender-e57-importer

Blender 5.1 (5.x) point cloud extension for importing large `.e57` scans, inspecting them with fine viewport point sizes, and exporting `.ply` files.

## Compatibility
- **Supported:** Blender **5.x** (tested and verified on **Blender 5.1**)
- **Exported PLY Verification:** Exported `.ply` files were cross-checked by importing into a Blender 3.6 point cloud workflow, though add-on support itself targets 5.x only.
- **Removed / Unsupported:** Blender 3.6 and 4.x add-on targets have been dropped.

## Repository Layout
- `e57_point_cloud_viewer/` — Blender 5.x extension source (`__init__.py`, `blender_manifest.toml`)
- `.github/workflows/` — Repository automation and packaging workflows

## Features
- Unlimited / full scan import support (`Max Points = 0` guard)
- High-precision viewport inspection (`Point Size` down to `0.001`)
- Direct **Export PLY** action in the `E57 Viewer` N-panel with mesh-selection guard and optional `Reset Object Offset`
- Non-destructive viewport controls (`Display %` and `Point Size` do not alter exported PLY vertex data)

## Installation (Blender 5.1)
1. Download or clone this repository (or grab a packaged ZIP from **Releases**).
2. In Blender 5.1, install and enable `e57_point_cloud_viewer` via **Edit > Preferences > Add-ons / Extensions**.
3. Open **3D Viewport > N-Panel > E57 Viewer**.
