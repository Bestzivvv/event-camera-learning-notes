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

# 创建 event count map
event_count_map = np.zeros((roi_height, roi_width), dtype=np.int32)

# 每个 event 在对应 pixel 上 +1
np.add.at(event_count_map, (y_local, x_local), 1)

# 设置阈值：只保留出现次数 >= threshold 的 pixel
threshold = 3

# 找出每个 event 所在 pixel 的 event count
event_counts_at_pixels = event_count_map[y_local, x_local]

# 只保留出现在“活跃 pixel”上的 events
filter_mask = event_counts_at_pixels >= threshold

x_filtered = x_roi[filter_mask]
y_filtered = y_roi[filter_mask]
p_filtered = p_roi[filter_mask]
t_filtered = t_roi[filter_mask]

print("Before filtering:", len(x_roi))
print("After filtering:", len(x_filtered))
print("Removed events:", len(x_roi) - len(x_filtered))
print(f"Keep ratio: {len(x_filtered) / len(x_roi) * 100:.2f}%")

# =========================
# 24. ROI 内每个 time window 计算 event center
# =========================

time_window_us = 500

time_edges = np.arange(
    t_roi.min(),
    t_roi.max() + time_window_us,
    time_window_us
)

center_x_list = []
center_y_list = []
center_t_list = []
event_count_list = []

for i in range(len(time_edges) - 1):
    start_t = time_edges[i]
    end_t = time_edges[i + 1]

    # 选出当前 time window 里的 ROI events
    time_mask = (t_roi >= start_t) & (t_roi < end_t)

    x_bin = x_roi[time_mask]
    y_bin = y_roi[time_mask]
    p_bin = p_roi[time_mask]

    # 如果这个时间窗口里没有 events，就跳过
    if len(x_bin) == 0:
        continue

    # 计算当前窗口内 events 的中心
    center_x = x_bin.mean()
    center_y = y_bin.mean()
    center_t = (start_t + end_t) / 2

    center_x_list.append(center_x)
    center_y_list.append(center_y)
    center_t_list.append(center_t)
    event_count_list.append(len(x_bin))


print("Number of center points:", len(center_x_list))

for i in range(len(center_x_list)):
    print(
        f"Frame {i + 1}: "
        f"t={center_t_list[i]:.0f} us, "
        f"center=({center_x_list[i]:.1f}, {center_y_list[i]:.1f}), "
        f"events={event_count_list[i]}"
    )

# =========================
# 27. 可视化 filtering 前后对比
# =========================

fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# 过滤前
axes[0].scatter(
    x_roi[p_roi == 1],
    y_roi[p_roi == 1],
    s=0.2,
    label="ON events"
)

axes[0].scatter(
    x_roi[p_roi == 0],
    y_roi[p_roi == 0],
    s=0.2,
    label="OFF events"
)

axes[0].set_xlim(x_min, x_max)
axes[0].set_ylim(y_max, y_min)
axes[0].set_title(f"Before filtering\n{len(x_roi)} events")
axes[0].set_xlabel("x")
axes[0].set_ylabel("y")
axes[0].legend()


# 过滤后
axes[1].scatter(
    x_filtered[p_filtered == 1],
    y_filtered[p_filtered == 1],
    s=0.2,
    label="ON events"
)

axes[1].scatter(
    x_filtered[p_filtered == 0],
    y_filtered[p_filtered == 0],
    s=0.2,
    label="OFF events"
)

axes[1].set_xlim(x_min, x_max)
axes[1].set_ylim(y_max, y_min)
axes[1].set_title(f"After filtering\n{len(x_filtered)} events")
axes[1].set_xlabel("x")
axes[1].set_ylabel("y")
axes[1].legend()

plt.tight_layout()
plt.show()