import tonic
import tonic.transforms as transforms
import matplotlib.pyplot as plt

sensor_size = tonic.datasets.NMNIST.sensor_size

transform = transforms.Compose([
    transforms.Denoise(filter_time=10000),
    transforms.ToFrame(
        sensor_size=sensor_size,
        n_time_bins=5
    )
])

dataset = tonic.datasets.NMNIST(
    save_to="./data",
    train=False,
    transform=transform
)

frames, label = dataset[0]

print("Label:", label)
print("Frames shape:", frames.shape)

fig, axes = plt.subplots(1, 3, figsize=(15, 5))

for i, ax in enumerate(axes):
    off_frame = frames[i, 0]
    on_frame = frames[i, 1]

    image = on_frame - off_frame

    ax.imshow(image)
    ax.set_title(f"Frame {i}\nlabel={label}")
    ax.axis("off")

plt.tight_layout()
plt.show()