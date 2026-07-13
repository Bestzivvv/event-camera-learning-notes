from pathlib import Path
from io import BytesIO

import numpy as np
import streamlit as st
from PIL import Image


# =========================
# 页面设置
# =========================
st.set_page_config(page_title="Temporal RGB GIF Viewer", layout="wide")
st.title("Temporal RGB GIF Viewer")
st.write("Three consecutive time windows are mapped to R, G, B channels.")


# =========================
# 读取 DAT 文件
# =========================
@st.cache_data
def read_dat_events(file_path, skip_events, num_events_to_read):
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

    raw_words = np.frombuffer(raw_data, dtype=np.uint32)
    raw_words = raw_words[: len(raw_words) // 2 * 2]

    timestamps = raw_words[0::2]
    data_words = raw_words[1::2]

    x = data_words & ((1 << 14) - 1)
    y = (data_words >> 14) & ((1 << 14) - 1)
    p = (data_words >> 28) & 1
    t = timestamps

    t_relative = t.astype(np.int64) - int(t[0])

    return x, y, p, t_relative, width, height


# =========================
# 单个时间窗口 -> intensity frame
# 不区分 ON/OFF，只统计 event 数量
# =========================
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


# =========================
# 生成一张 temporal RGB frame
# R = 第1段, G = 第2段, B = 第3段
# =========================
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

    return rgb_image, (r_count, g_count, b_count), (r_start, b_end)


# =========================
# 生成整段 RGB frames
# =========================
@st.cache_data
def generate_rgb_frames(
    x,
    y,
    t_relative,
    width,
    height,
    channel_window_us,
    clip_value
):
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

    return rgb_frames, rgb_event_counts, rgb_time_ranges


# =========================
# RGB frames -> GIF bytes
# =========================
def rgb_frames_to_gif_bytes(rgb_frames, fps):
    pil_frames = []

    for frame in rgb_frames:
        frame_uint8 = (np.clip(frame, 0, 1) * 255).astype(np.uint8)
        pil_img = Image.fromarray(frame_uint8)
        pil_frames.append(pil_img)

    gif_buffer = BytesIO()

    duration_ms = int(1000 / fps)

    pil_frames[0].save(
        gif_buffer,
        format="GIF",
        save_all=True,
        append_images=pil_frames[1:],
        duration=duration_ms,
        loop=0
    )

    gif_buffer.seek(0)
    return gif_buffer.getvalue()


# =========================
# 查找 DAT 文件
# =========================
dat_files = list(Path(".").glob("*.dat"))

if len(dat_files) == 0:
    st.error("No .dat file found in this folder.")
    st.stop()

dat_file_names = [file.name for file in dat_files]
selected_file_name = st.sidebar.selectbox("Choose DAT file", dat_file_names)
file_path = Path(selected_file_name)


# =========================
# 侧边栏参数
# =========================
st.sidebar.header("Parameters")

skip_events = st.sidebar.number_input(
    "skip_events",
    min_value=0,
    max_value=50_000_000,
    value=5_000_000,
    step=100_000
)

num_events_to_read = st.sidebar.number_input(
    "num_events_to_read",
    min_value=10_000,
    max_value=2_000_000,
    value=200_000,
    step=10_000
)

time_window_us = st.sidebar.slider(
    "time_window_us (per channel)",
    min_value=10,
    max_value=5000,
    value=100,
    step=10
)

clip_value = st.sidebar.slider(
    "clip_value",
    min_value=1,
    max_value=20,
    value=3,
    step=1
)

fps = st.sidebar.slider(
    "GIF fps",
    min_value=1,
    max_value=30,
    value=10,
    step=1
)


# =========================
# 读取事件
# =========================
x, y, p, t_relative, width, height = read_dat_events(
    file_path,
    skip_events,
    num_events_to_read
)

st.write("### Event data info")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Width", width)
col2.metric("Height", height)
col3.metric("Events loaded", len(x))
col4.metric("Duration / us", int(t_relative.max() - t_relative.min()))

st.write(
    f"x range: {x.min()} - {x.max()} | "
    f"y range: {y.min()} - {y.max()} | "
    f"p values: {set(p)}"
)


# =========================
# 生成 RGB frames
# =========================
rgb_frames, rgb_event_counts, rgb_time_ranges = generate_rgb_frames(
    x,
    y,
    t_relative,
    width,
    height,
    time_window_us,
    clip_value
)

if len(rgb_frames) == 0:
    st.warning("Current time_window_us is too large for this event chunk.")
    st.stop()

st.write("### RGB video info")
st.write(f"Total RGB frames: {len(rgb_frames)}")
st.write(f"Each RGB frame covers: {time_window_us * 3} us")

# 先预览第一帧
st.write("### Preview")
st.image(
    rgb_frames[0],
    caption="Preview of first RGB frame",
    use_container_width=True
)


# =========================
# 点击按钮生成 GIF
# =========================
if st.button("Generate and Play RGB GIF"):
    with st.spinner("Generating GIF..."):
        gif_bytes = rgb_frames_to_gif_bytes(rgb_frames, fps)

    st.success("GIF generated.")

    st.write("### RGB GIF Playback")
    st.image(
        gif_bytes,
        caption="Temporal RGB GIF: R = early, G = middle, B = late",
        use_container_width=True
    )

    st.download_button(
        label="Download RGB GIF",
        data=gif_bytes,
        file_name="temporal_rgb.gif",
        mime="image/gif"
    )