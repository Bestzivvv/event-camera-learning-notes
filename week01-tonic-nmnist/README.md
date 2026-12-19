# Week 1: Tonic and the N-MNIST dataset

Practice with the [Tonic](https://github.com/neuromorphs/tonic) library on N-MNIST, an event-based version of MNIST.

## What I learned

- Loading N-MNIST samples with Tonic
- Converting events to frames with `ToFrame` (by number of time bins and by time window)
- Removing noise with `Denoise` and comparing the result
- Chaining transforms with `Compose`

## Code

| Script | Purpose |
| --- | --- |
| `show_nmnist_digit.py` | Find and display a sample of a given digit |
| `toframe_practice.py` | Try `ToFrame` with different settings |
| `denoise.py` | Apply `Denoise` to one sample |
| `denoise_then_toframe.py` | Denoise, then convert to frames in one transform |

The dataset is downloaded to `./data` on first run.

## Results

| Digit samples | Denoise comparison |
| --- | --- |
| ![Digit 0](figures/nmnist_digit_0.png) | ![Denoise](figures/denoise_comparison.png) |

| ToFrame by time bins | ToFrame by time window |
| --- | --- |
| ![Bins](figures/toframe_n_time_bins.png) | ![Window](figures/toframe_time_window.png) |
