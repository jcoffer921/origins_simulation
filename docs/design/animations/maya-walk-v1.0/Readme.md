# ORIGIN • Maya walk study v1.0

Open Origin-Maya-Walk.mp4 to compare one gait at three speeds. Maya-Directional-Reference.png shows the original turnaround. Maya-Pose-Guide.png labels the simplified animation poses.

## Using the frames

Maya-Atlas.png has a transparent background. The 20 individual PNGs in Frames contain the same pixels. There is no shadow baked into the sprites. The presentation adds one for readability.

| Layout | Order |
| --- | --- |
| Rows from top | Front, back, left, right |
| Columns from left | Idle, contact A, pass A, contact B, pass B |
| Cell | 32 × 48 pixels, no padding between cells |
| Ground anchor | (16, 46) from the upper left at (0, 0), immediately below the lowest boot pixel |

Use the first column when stationary. Loop columns 2 through 5 while moving. In a contact pose both boots touch the ground in profile. In a passing pose the swinging leg crosses the planted one. Both profiles share a mirrored sequence. Inspect with nearest-neighbor scaling.

## Timing study

The preview uses a fixed four-pose cycle. In the side view the character moves four source pixels per pose. Matching travel and pose changes keeps the planted foot in place between steps. The front and back examples walk in place for comparison.

| Sample | Poses per second | Cycles in the 12.8-second walk |
| --- | ---: | ---: |
| 0.75× | 3.75 | 12 |
| 1.00× | 5 | 16 |
| 1.25× | 6.25 | 20 |

The preview holds idle for 0.8 seconds before and after the walk. These speeds illustrate how mood could affect pace. No mood assignments are fixed. This is an art study with one adult. The frame size, cadence and fit across other builds remain open. Test the silhouette at map size before extending the set. No simulation behavior is included.
