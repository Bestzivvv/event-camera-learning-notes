# Week 2: Mapping time windows to RGB

An early experiment towards colour visualisation: three consecutive time windows of events are mapped to the R, G and B channels of one image.

## What I did

- Skipped the first 5,000,000 events and read 200k or 550k events
- Split events into time windows of 100, 200 and 300 µs
- Assigned consecutive windows to R, G, B and exported GIFs
- Built a small Streamlit viewer to compare settings interactively

## Code

| Script | Purpose |
| --- | --- |
| `rgb_temporal_gif.py` | Generate RGB GIFs from a `.dat` recording |
| `rgb_gif_viewer_app.py` | Streamlit viewer (`streamlit run rgb_gif_viewer_app.py`) |

## Results (skip 5M events, read 200k)

| 100 µs | 200 µs | 300 µs |
| --- | --- | --- |
| ![100us](figures/skip5M_read200k_100us.gif) | ![200us](figures/skip5M_read200k_200us.gif) | ![300us](figures/skip5M_read200k_300us.gif) |

Results for 550k events are in [`figures/`](figures/).
