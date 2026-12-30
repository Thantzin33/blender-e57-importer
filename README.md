# blender-e57-importer

Blender 5.1 (5.x) point cloud extension for importing large `.e57` scans, inspecting with fine point sizes, and exporting `.ply` files.

## Active Target
- **Primary Add-on / Extension:** `e57_point_cloud_viewer` (tested on **Blender 5.1**)
- **Legacy Folder:** `e57_point_cloud_viewer_36` (kept in repository for reference only; no longer actively maintained)

## Features
- Unlimited / full scan import support (`Max Points = 0` guard)
- High-precision viewport inspection (`Point Size` down to `0.001`)
- Direct **Export PLY** action in the `E57 Viewer` N-panel with mesh-selection guard and optional `Reset Object Offset`
- Non-destructive viewport controls (`Display %` and `Point Size` do not alter exported PLY vertex data)

## Installation (Blender 5.1)
1. Download or clone this repository.
2. Open Blender 5.1 and install/enable `e57_point_cloud_viewer` from **Edit > Preferences**.
3. Open **3D Viewport > N-Panel > E57 Viewer**.
