# Week 1: Prophesee basics with a spinner recording

First steps with raw event data from a Prophesee event camera, using a recording of a rotating spinner.

## What I learned

- Decoding a Prophesee `.dat` file into `(x, y, t, p)` events
- Plotting the first 100,000 events and accumulating events into frames
- Filtering noisy events
- Selecting a region of interest (ROI) and comparing it with the full event stream
- Tracking the centre of events in each time window to follow the spinner's motion

## Code

| Script | Purpose |
| --- | --- |
| `read_first_100k_events.py` | Read and plot the first 100k events |
| `spinner_frame_play.py` | Accumulate events into frames and export an animation |
| `filter_events.py` | Compare raw and filtered events |
| `roi_mask_snippet.py` | ROI mask snippet (run after loading events) |
| `roi_frame_play.py` | Play event frames inside the ROI |
| `center_trajectory_snippet.py` | Event-centre trajectory snippet (run after loading events) |
| `roi_center_trajectory.py` | Event-centre trajectory inside the ROI |

Run the full scripts from a folder that contains a `.dat` recording.

## Results

| Event frames | ROI events |
| --- | --- |
| ![Event frames](figures/event_frames.gif) | ![ROI events](figures/roi_events.gif) |

| Filtered vs raw | ROI centre trajectory |
| --- | --- |
| ![Filtered events](figures/filtered_events_comparison.png) | ![Trajectory](figures/roi_center_trajectory_more_frames.png) |
