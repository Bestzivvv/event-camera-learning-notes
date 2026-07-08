import tonic
import tonic.transforms as transforms
import matplotlib.pyplot as plt

dataset = tonic.datasets.NMNIST(
    save_to="./data",
    train=False
)

events, label = dataset[0]

denoise = transforms.Denoise(
    filter_time=10000
)

events_clean = denoise(events)

print("Label:", label)
print("Before denoise:", len(events))
print("After denoise:", len(events_clean))
print("Removed events:", len(events) - len(events_clean))

fig, axes = plt.subplots(1, 2, figsize=(10, 5))

#original
x = events["x"]
y = events["y"]
p = events["p"]

axes[0].scatter(x[p == 1], y[p == 1], s=2, label="ON events")
axes[0].scatter(x[p == 0], y[p == 0], s=2, label="OFF events")
axes[0].invert_yaxis()
axes[0].set_title(f"Raw events\ncount={len(events)}")
axes[0].set_xlabel("x")
axes[0].set_ylabel("y")
axes[0].legend()

#denoise
x_clean = events_clean["x"]
y_clean = events_clean["y"]
p_clean = events_clean["p"]

axes[1].scatter(x_clean[p_clean == 1], y_clean[p_clean == 1], s=2, label="ON events")
axes[1].scatter(x_clean[p_clean == 0], y_clean[p_clean == 0], s=2, label="OFF events")
axes[1].invert_yaxis()
axes[1].set_title(f"Denoised events\ncount={len(events_clean)}")
axes[1].set_xlabel("x")
axes[1].set_ylabel("y")
axes[1].legend()

plt.tight_layout()
plt.show()