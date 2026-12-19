from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt


# =========================
# 1. 找到项目文件夹里的 .dat 文件
# =========================
dat_files = list(Path(".").glob("*.dat"))

if len(dat_files) == 0:
    print("No .dat file found!")
    raise SystemExit

file_path = dat_files[0]

print("Using file:", file_path.name)


# =========================
# 2. 设置读取参数
# =========================
skip_events = 1_000_000        # 跳过前面多少个 events
num_events_to_read = 200_000   # 读取多少个 events


# =========================
# 3. 打开 DAT 文件，读取 header
# =========================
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

    # =========================
    # 4. 跳到想读取的位置
    # =========================
    start_position = data_start_position + skip_events * event_size
    f.seek(start_position)

    # =========================
    # 5. 读取一段 binary event data
    # =========================
    raw_data = f.read(num_events_to_read * event_size)


# =========================
# 6. 从 header 里提取 width 和 height
# =========================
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


# =========================
# 7. 把 binary data 转成 uint32
# =========================
raw_words = np.frombuffer(raw_data, dtype=np.uint32)

# 每个 event = 2 个 uint32
# 第一个 uint32 是 timestamp
# 第二个 uint32 是打包后的 x, y, p
timestamps = raw_words[0::2]
data_words = raw_words[1::2]


# =========================
# 8. 解码 x, y, p, t
# =========================
x = data_words & ((1 << 14) - 1)
y = (data_words >> 14) & ((1 << 14) - 1)
p = (data_words >> 28) & 1
t = timestamps

# 转成相对时间，更好理解
t_relative = t.astype(np.int64) - int(t[0])


# =========================
# 9. 打印检查信息
# =========================
print("Skipped events:", skip_events)
print("Decoded events:", len(x))

print("x range:", x.min(), x.max())
print("y range:", y.min(), y.max())
print("p values:", set(p))
print("t relative range:", t_relative.min(), t_relative.max(), "microseconds")

# =========================
# 1. 设置 ROI 区域
# =========================
x_min = 150
x_max = 450
y_min = 50
y_max = 350

roi_width = x_max - x_min + 1
roi_height = y_max - y_min + 1


# =========================
# 2. 筛选 ROI events
# =========================
roi_mask = (
    (x >= x_min) & (x <= x_max) &
    (y >= y_min) & (y <= y_max)
)

x_roi = x[roi_mask]
y_roi = y[roi_mask]
p_roi = p[roi_mask]
t_roi = t_relative[roi_mask]

# 把全局坐标转换成 ROI 内部坐标
x_local = x_roi - x_min
y_local = y_roi - y_min

print("Original events:", len(x))
print("ROI events:", len(x_roi))
print("ROI shape:", roi_height, roi_width)


# =========================
# 3. 设置 time window
# =========================
time_window_us = 500
clip_value = 10
pause_time = 0.2

time_edges = np.arange(
    t_roi.min(),
    t_roi.max() + time_window_us,
    time_window_us
)

frames = []
frame_event_counts = []


# =========================
# 4. 每个 time window 生成一张 ROI frame
# =========================
for i in range(len(time_edges) - 1):
    start_t = time_edges[i]
    end_t = time_edges[i + 1]

    time_mask = (t_roi >= start_t) & (t_roi < end_t)

    x_bin = x_local[time_mask]
    y_bin = y_local[time_mask]
    p_bin = p_roi[time_mask]

    frame_on = np.zeros((roi_height, roi_width), dtype=np.float32)
    frame_off = np.zeros((roi_height, roi_width), dtype=np.float32)

    on_mask = p_bin == 1
    off_mask = p_bin == 0

    np.add.at(frame_on, (y_bin[on_mask], x_bin[on_mask]), 1)
    np.add.at(frame_off, (y_bin[off_mask], x_bin[off_mask]), 1)

    event_frame = frame_on - frame_off
    display_frame = np.clip(event_frame, -clip_value, clip_value)

    frames.append(display_frame)
    frame_event_counts.append(len(x_bin))


print("Number of ROI frames:", len(frames))
print("Time window:", time_window_us, "us")


from matplotlib.animation import FuncAnimation, PillowWriter

# =========================
# 5. 保存 ROI event video 为 GIF
# =========================

fig, ax = plt.subplots(figsize=(8, 6))

# 先显示第一帧
im = ax.imshow(
    frames[0],
    cmap="bwr",
    vmin=-clip_value,
    vmax=clip_value
)

# colorbar 只创建一次，不要每一帧都创建
cbar = fig.colorbar(im, ax=ax, label="ON - OFF event count")

ax.set_xlabel("x in ROI")
ax.set_ylabel("y in ROI")


def update(i):
    # 更新图像数据
    im.set_data(frames[i])

    # 更新标题
    ax.set_title(
        f"ROI Event Frame {i + 1}/{len(frames)}\n"
        f"{int(time_edges[i])}-{int(time_edges[i + 1])} us, "
        f"{frame_event_counts[i]} events"
    )

    return [im]


# pause_time 原本是 plt.pause 用的秒数
# interval 需要的是毫秒，所以乘以 1000
ani = FuncAnimation(
    fig,
    update,
    frames=len(frames),
    interval=pause_time * 1000,
    blit=False
)

# 保存为 GIF
ani.save(
    "roi_event_video.gif",
    writer=PillowWriter(fps=int(1 / pause_time))
)

plt.show()