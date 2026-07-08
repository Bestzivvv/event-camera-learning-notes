import tonic
import matplotlib.pyplot as plt

target_label = 9


dataset = tonic.datasets.NMNIST(
    save_to="./data",
    train=False
)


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


t_min = events["t"].min()
t_max = events["t"].max()

time_1 = t_min + (t_max - t_min) / 3
time_2 = t_min + 2 * (t_max - t_min) / 3

events_part1 = events[events["t"] < time_1]
events_part2 = events[(events["t"] >= time_1) & (events["t"] < time_2)]
events_part3 = events[events["t"] >= time_2]

parts = [events_part1, events_part2, events_part3]
titles = ["First 1/3 time", "Middle 1/3 time", "Last 1/3 time"]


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