import tonic
import matplotlib.pyplot as plt

# =========================
# 1. 选择你想看的数字
# =========================
target_label = 9   # 想看数字几，就改这里：0,1,2,3,4,5,6,7,8,9

# =========================
# 2. 加载 N-MNIST 数据集
# =========================
dataset = tonic.datasets.NMNIST(
    save_to="./data",
    train=False
)

# =========================
# 3. 在 dataset 里寻找 label = target_label 的 sample
# =========================
for i in range(len(dataset)):
    events, label = dataset[i]

    if label == target_label:
        print("Found target label at index:", i)
        break

print("Label:", label)
print("Number of events:", len(events))
print("t min:", events["t"].min())
print("t max:", events["t"].max())
print("x range:", events["x"].min(), events["x"].max())
print("y range:", events["y"].min(), events["y"].max())

# =========================
# 4. 画出全部 events
# =========================
x = events["x"]
y = events["y"]
p = events["p"]

plt.figure(figsize=(5, 5))

plt.scatter(
    x[p == 1],
    y[p == 1],
    s=2,
    label="ON events"
)

plt.scatter(
    x[p == 0],
    y[p == 0],
    s=2,
    label="OFF events"
)

plt.gca().invert_yaxis()
plt.title(f"All events, label={label}, events={len(events)}")
plt.xlabel("x")
plt.ylabel("y")
plt.legend()
plt.show()

# =========================
# 5. 按时间切成 3 段
# =========================
t_min = events["t"].min()
t_max = events["t"].max()

time_1 = t_min + (t_max - t_min) / 3
time_2 = t_min + 2 * (t_max - t_min) / 3

events_part1 = events[events["t"] < time_1]
events_part2 = events[(events["t"] >= time_1) & (events["t"] < time_2)]
events_part3 = events[events["t"] >= time_2]

parts = [events_part1, events_part2, events_part3]
titles = ["First 1/3 time", "Middle 1/3 time", "Last 1/3 time"]

# =========================
# 6. 把三段 events 画在同一个窗口
# =========================
fig, axes = plt.subplots(1, 3, figsize=(15, 5))

for ax, part, title in zip(axes, parts, titles):
    x = part["x"]
    y = part["y"]
    p = part["p"]

    ax.scatter(
        x[p == 1],
        y[p == 1],
        s=2,
        label="ON events"
    )

    ax.scatter(
        x[p == 0],
        y[p == 0],
        s=2,
        label="OFF events"
    )

    ax.invert_yaxis()
    ax.set_title(f"{title}\nlabel={label}, events={len(part)}")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.legend()

plt.tight_layout()
plt.show()