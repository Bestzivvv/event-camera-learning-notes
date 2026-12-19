# Event Camera Learning Notes

Weekly notes and practice code from my 2026 summer research internship at the University of Manchester, where I learned to work with event cameras (Prophesee EVK4) and event-based datasets (Tonic / N-MNIST).

This work led to my main project: [Event-Based Colour Reconstruction](https://github.com/Bestzivvv/event-camera-colour-reconstruction).

## Learning path

| Week | Topic | What I did | Preview |
| --- | --- | --- | --- |
| 1 | [Prophesee basics: spinner recording](week01-prophesee-spinner/) | Decoded `.dat` event streams, filtered noise, selected an ROI and tracked the event centre over time | <img src="week01-prophesee-spinner/figures/roi_events.gif" width="220"> |
| 1 | [Tonic and N-MNIST](week01-tonic-nmnist/) | Loaded N-MNIST, converted events to frames, compared denoising settings | <img src="week01-tonic-nmnist/figures/denoise_comparison.png" width="220"> |
| 2 | [RGB temporal mapping](week02-rgb-temporal-mapping/) | Mapped three consecutive time windows to R, G, B channels and compared 100/200/300 µs windows | <img src="week02-rgb-temporal-mapping/figures/skip5M_read200k_100us.gif" width="220"> |

## Repository structure

```text
event-camera-learning-notes/
├── week01-prophesee-spinner/     # Prophesee .dat decoding, filtering, ROI, trajectory
│   ├── code/
│   └── figures/
├── week01-tonic-nmnist/          # Tonic transforms on the N-MNIST dataset
│   ├── code/
│   └── figures/
├── week02-rgb-temporal-mapping/  # Time-window to RGB visualisation
│   ├── code/
│   └── figures/
└── notes/                        # General notes
```

## Setup

```bash
pip install -r requirements.txt
```

Scripts that read Prophesee recordings look for a `.dat` file in the folder they are run from. Raw recordings are not included in this repository.

## Notice

This repository only contains my own learning notes and practice code. It does not include confidential code, internal data, private documents, or unpublished research materials.
