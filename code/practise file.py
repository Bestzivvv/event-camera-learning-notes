import tonic
import tonic.transforms as transforms
import matplotlib.pyplot as plt

dataset = tonic.datasets.NMNIST(
    save_to="./data",
    train=False
)

events, label = dataset[0]

sensor_size = tonic.datasets.NMNIST.sensor_size

frame_transform = transforms.ToFrame(
    sensor_size=sensor_size,
    n_time_bins=5
)

frames = frame_transform(events)

print("Label:", label)
print("Number of events:", len(events))
print("Sensor size:", sensor_size)
print("Frames shape:", frames.shape)

fig, axes = plt.subplots(1, 5, figsize=(15, 5))

for i, ax in enumerate(axes):
    off_frame = frames[i, 0]
    on_frame = frames[i, 1]

    image = on_frame - off_frame

    ax.imshow(image)
    ax.set_title(f"Frame {i}, label={label}")
    ax.axis("off")

plt.tight_layout()
plt.show()