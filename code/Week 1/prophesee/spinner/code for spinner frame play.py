from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

#Find dat file
dat_files = list(Path(".").glob("*.dat"))

if len(dat_files) == 0:
    print("No .dat file found!")
    raise SystemExit

file_path = dat_files[0]
print("Using file:", file_path.name)

#set parameter

skip_events = 5_000_000        #how many events want to skip
num_events_to_read = 200_000   #how many events need to read

time_window_us = 500          #every 5000 us generates a frame
clip_value = 20                #Show the color clipping range
pause_time = 0.2

#read header + read raw events
header_lines = []

with open(file_path, "rb") as f:
    while True:
        first_byte = f.read(1)

        if first_byte == b"%":
            line = (first_byte + f.readline()).decode("latin1").strip()
            header_lines.append(line)
        else:
            event_type = first_byte[0]
            event_size = f.read(1)[0]
            data_start_position = f.tell()
            break

    start_position = data_start_position + skip_events * event_size
    f.seek(start_position)

    #read binary data
    raw_data = f.read(num_events_to_read * event_size)



#get width and height from header
width = None
height = None

for line in header_lines:
    if line.startswith("% Width"):
        width = int(line.split()[-1])
    if line.startswith("% Height"):
        height = int(line.split()[-1])

print("Width:", width)
print("Height:", height)
print("Event type:", event_type)
print("Event size:", event_size)
print("Data starts at byte:", data_start_position)



#decoder x, y, p, t

raw_words = np.frombuffer(raw_data, dtype=np.uint32)

#To prevent the length from being an even number in extreme cases
raw_words = raw_words[: len(raw_words) // 2 * 2]

timestamps = raw_words[0::2]
data_words = raw_words[1::2]

x = data_words & ((1 << 14) - 1)
y = (data_words >> 14) & ((1 << 14) - 1)
p = (data_words >> 28) & 1
t = timestamps

t_relative = t.astype(np.int64) - int(t[0])

print("Skipped events:", skip_events)
print("Decoded events:", len(x))
print("x range:", x.min(), x.max())
print("y range:", y.min(), y.max())
print("p values:", set(p))
print("t relative range:", t_relative.min(), t_relative.max(), "us")



#Convert events within a time window into frames

def events_to_frame(x_bin, y_bin, p_bin, width, height, clip_value=10):
    frame_on = np.zeros((height, width), dtype=np.float32)
    frame_off = np.zeros((height, width), dtype=np.float32)

    #make sure the safe pixel position
    valid = (
        (x_bin >= 0) & (x_bin < width) &
        (y_bin >= 0) & (y_bin < height)
    )

    x_valid = x_bin[valid]
    y_valid = y_bin[valid]
    p_valid = p_bin[valid]

    on_mask = p_valid == 1
    off_mask = p_valid == 0

    # accumulates ON / OFF events
    np.add.at(frame_on, (y_valid[on_mask], x_valid[on_mask]), 1)
    np.add.at(frame_off, (y_valid[off_mask], x_valid[off_mask]), 1)

    # ON - OFF
    event_frame = frame_on - frame_off

    #Crop the display area to make the colors more prominent.
    display_frame = np.clip(event_frame, -clip_value, clip_value)

    return display_frame



#Cut into multiple frames according to a fixed time window.
time_edges = np.arange(
    t_relative.min(),
    t_relative.max() + time_window_us,
    time_window_us
)

frames = []
frame_event_counts = []

for i in range(len(time_edges) - 1):
    start_t = time_edges[i]
    end_t = time_edges[i + 1]

    time_mask = (t_relative >= start_t) & (t_relative < end_t)

    x_bin = x[time_mask]
    y_bin = y[time_mask]
    p_bin = p[time_mask]

    frame = events_to_frame(
        x_bin,
        y_bin,
        p_bin,
        width,
        height,
        clip_value=clip_value
    )

    frames.append(frame)
    frame_event_counts.append(len(x_bin))

print("Number of frames:", len(frames))
print("Time window:", time_window_us, "us")



#Play event frames like a video
output_file = "event_frames_video.gif"

fps = int(1 / pause_time)

fig, ax = plt.subplots(figsize=(8, 6))

im = ax.imshow(
    frames[0],
    cmap="bwr",
    vmin=-clip_value,
    vmax=clip_value
)

title = ax.set_title("")
ax.set_xlabel("x")
ax.set_ylabel("y")

cbar = fig.colorbar(im, ax=ax)
cbar.set_label("ON - OFF event count")


def update(frame_index):
    frame = frames[frame_index]

    im.set_data(frame)

    title.set_text(
        f"Event Frame {frame_index + 1}/{len(frames)}\n"
        f"{int(time_edges[frame_index])}-{int(time_edges[frame_index + 1])} us, "
        f"{frame_event_counts[frame_index]} events"
    )

    return im, title


animation = FuncAnimation(
    fig,
    update,
    frames=len(frames),
    interval=pause_time * 1000,
    blit=False
)

animation.save(
    output_file,
    writer=PillowWriter(fps=fps)
)

plt.close()

print("Saved video to:", output_file)