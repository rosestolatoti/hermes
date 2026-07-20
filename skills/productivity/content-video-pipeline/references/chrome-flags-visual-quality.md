# Chrome Flags for Visual Quality on Android Emulator

When using Chrome on Android emulator for screen recordings or demos, these flags improve visual quality significantly. Enable via `chrome://flags`.

## GPU & Rendering

| Flag URL | Name | Recommended |
|---|---|---|
| `chrome://flags/#enable-gpu-rasterization` | GPU rasterization | **Enabled** |
| `chrome://flags/#enable-zero-copy` | Zero-copy rasterizer | **Enabled** |
| `chrome://flags/#enable-vulkan` | Vulkan graphics API | **Enabled** (if present) |
| `chrome://flags/#ignore-gpu-blocklist` | Ignore GPU blocklist | **Enabled** |
| `chrome://flags/#enable-skia-renderer` | Skia renderer | **Enabled** |
| `chrome://flags/#use-angle` | ANGLE graphics backend | Set to OpenGL or Vulkan |

## Font Rendering & Antialiasing

| Flag URL | Name | Recommended |
|---|---|---|
| `chrome://flags/#lcd-text-aa` | LCD text antialiasing | **Enabled** |
| `chrome://flags/#enable-font-cache-scaling` | Font cache scaling | **Enabled** |
| `chrome://flags/#subpixel-rendering` | Subpixel rendering | Look for it — may be renamed |

## Compositing & Animation

| Flag URL | Name | Recommended |
|---|---|---|
| `chrome://flags/#enable-threaded-compositing` | Threaded compositing | **Enabled** |
| `chrome://flags/#enable-accelerated-2d-canvas` | Accelerated 2D canvas | **Enabled** |
| `chrome://flags/#enable-smooth-scrolling` | Smooth scrolling | **Enabled** |
| `chrome://flags/#overlay-scrollbars` | Overlay scrollbars | **Enabled** (cleaner look) |

## WebGL / WebGPU

| Flag URL | Name | Recommended |
|---|---|---|
| `chrome://flags/#enable-webgl` | WebGL | **Enabled** |
| `chrome://flags/#enable-webgl2` | WebGL 2.0 | **Enabled** |
| `chrome://flags/#enable-unsafe-webgpu` | WebGPU | **Enabled** |

## Video

| Flag URL | Name | Recommended |
|---|---|---|
| `chrome://flags/#disable-accelerated-video-decode` | Hardware video decode | Keep **Enabled** (don't disable) |
| `chrome://flags/#disable-accelerated-video-encode` | Hardware video encode | Keep **Enabled** (don't disable) |

## Note

Not all flags appear on Android Chrome — the mobile version has a reduced set compared to desktop. Search each flag in the chrome://flags search bar. Flags that don't appear simply aren't available in that Chrome build. After changing, click "Relaunch" at the bottom of the page.