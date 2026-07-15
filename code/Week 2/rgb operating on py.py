from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter


# 1. parameters setting

skip_events = 5_000_000
num_events_to_read = 200_000

channel_window_us = 100      # 每个颜色通道的时间窗口：100 us
clip_value = 3               # 颜色亮度裁剪值
fps = 10                     # GIF 播放帧率

output_file = "temporal_rgb.gif"


# 2. find .dat file

dat_files = list(Path(".").glob("*.dat"))

if len(dat_files) == 0:
    print("No .dat file found in this folder.")
    raise SystemExit

file_path = dat_files[0]
print("Using file:", file_path.name)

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

    raw_data = f.read(num_events_to_read * event_size)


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


# 5. decoder events
# two uint32:
# first timestamp
# second data word


raw_words = np.frombuffer(raw_data, dtype=np.uint32)

raw_words = raw_words[: len(raw_words) // 2 * 2]

timestamps = raw_words[0::2]
data_words = raw_words[1::2]

x = data_words & ((1 << 14) - 1)
y = (data_words >> 14) & ((1 << 14) - 1)
p = (data_words >> 28) & 1

t = timestamps
t_relative = t.astype(np.int64) - int(t[0])

print("Decoded events:", len(x))
print("x range:", x.min(), x.max())
print("y range:", y.min(), y.max())
print("p values:", set(p))
print("t relative range:", t_relative.min(), t_relative.max(), "us")



# 6. single time window -> intensity frame
# don't separate ON/OFF，only count event number

def make_intensity_frame(x, y, t_relative, start_t, end_t, width, height):
    time_mask = (t_relative >= start_t) & (t_relative < end_t)

    x_bin = x[time_mask]
    y_bin = y[time_mask]

    frame = np.zeros((height, width), dtype=np.float32)

    valid = (
        (x_bin >= 0) & (x_bin < width) &
        (y_bin >= 0) & (y_bin < height)
    )

    x_valid = x_bin[valid]
    y_valid = y_bin[valid]

    np.add.at(frame, (y_valid, x_valid), 1)

    return frame, len(x_valid)



# 7. three continuous time windows -> a single RGB frame
# R = early events
# G = middle events
# B = late events


def make_temporal_rgb_frame(
    x,
    y,
    t_relative,
    start_t,
    channel_window_us,
    width,
    height,
    clip_value
):
    r_start = start_t
    r_end = r_start + channel_window_us

    g_start = r_end
    g_end = g_start + channel_window_us

    b_start = g_end
    b_end = b_start + channel_window_us

    r_frame, r_count = make_intensity_frame(
        x, y, t_relative, r_start, r_end, width, height
    )

    g_frame, g_count = make_intensity_frame(
        x, y, t_relative, g_start, g_end, width, height
    )

    b_frame, b_count = make_intensity_frame(
        x, y, t_relative, b_start, b_end, width, height
    )

    r_norm = np.clip(r_frame, 0, clip_value) / clip_value
    g_norm = np.clip(g_frame, 0, clip_value) / clip_value
    b_norm = np.clip(b_frame, 0, clip_value) / clip_value

    rgb_image = np.zeros((height, width, 3), dtype=np.float32)

    rgb_image[:, :, 0] = r_norm
    rgb_image[:, :, 1] = g_norm
    rgb_image[:, :, 2] = b_norm

    event_counts = (r_count, g_count, b_count)
    time_range = (r_start, b_end)

    return rgb_image, event_counts, time_range



# 8. generate all RGB frames

rgb_duration_us = channel_window_us * 3

start_times = np.arange(
    t_relative.min(),
    t_relative.max() - rgb_duration_us,
    rgb_duration_us
)

rgb_frames = []
rgb_event_counts = []
rgb_time_ranges = []

for start_t in start_times:
    rgb_image, event_counts, time_range = make_temporal_rgb_frame(
        x,
        y,
        t_relative,
        start_t,
        channel_window_us,
        width,
        height,
        clip_value
    )

    rgb_frames.append(rgb_image)
    rgb_event_counts.append(event_counts)
    rgb_time_ranges.append(time_range)

print("Number of RGB frames:", len(rgb_frames))
print("Each RGB frame covers:", rgb_duration_us, "us")
print("Each channel window:", channel_window_us, "us")



# 9. show and display RGB GIF

fig, ax = plt.subplots(figsize=(8, 6))

im = ax.imshow(rgb_frames[0])
title = ax.set_title("")
ax.set_xlabel("x")
ax.set_ylabel("y")


def update(frame_index):
    rgb_image = rgb_frames[frame_index]
    r_count, g_count, b_count = rgb_event_counts[frame_index]
    start_t, end_t = rgb_time_ranges[frame_index]

    im.set_data(rgb_image)

    title.set_text(
        f"Temporal RGB Frame {frame_index + 1}/{len(rgb_frames)}\n"
        f"{int(start_t)}-{int(end_t)} us | "
        f"R={r_count}, G={g_count}, B={b_count}"
    )

    return im, title


animation = FuncAnimation(
    fig,
    update,
    frames=len(rgb_frames),
    interval=1000 / fps,
    blit=False
)

animation.save(
    output_file,
    writer=PillowWriter(fps=fps)
)

print("Saved RGB GIF to:", output_file)

plt.show()