from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

dat_files = list(Path(".").glob("*.dat"))

if len(dat_files) == 0:
    print("No .dat file found!")
    raise SystemExit

file_path = dat_files[0]

print("Using file:", file_path.name)

num_events_to_read = 100000

with open(file_path, "rb") as f:
    #skip header
    while True:
        first_byte = f.read(1)

        if first_byte == b"%":
            f.readline()
        else:
            event_type = first_byte[0]
            event_size = f.read(1)[0]
            data_start_position = f.tell()
            break

    print("Event type:", event_type)
    print("Event size:", event_size)
    print("Data starts at:", data_start_position)

    #read the first 100000 events
    raw_data = f.read(num_events_to_read * event_size)

#each event is two uint32 combination
raw_words = np.frombuffer(raw_data, dtype=np.uint32)

# first uint32 is time
# second uint32 is x/y/p data
timestamps = raw_words[0::2]
data_words = raw_words[1::2]

#decoder x, y, p
x = data_words & ((1 << 14) - 1)
y = (data_words >> 14) & ((1 << 14) - 1)
p = (data_words >> 28) & 1
t = timestamps

#relative time
t_relative = t - t[0]

print("Decoded events:", len(x))
print("x range:", x.min(), x.max())
print("y range:", y.min(), y.max())
print("p values:", set(p))
print("t relative range:", t_relative.min(), t_relative.max())

#drawing
plt.figure(figsize=(8, 6))

plt.scatter(
    x[p == 1],
    y[p == 1],
    s=0.2,
    label="ON events"
)

plt.scatter(
    x[p == 0],
    y[p == 0],
    s=0.2,
    label="OFF events"
)

plt.gca().invert_yaxis()
plt.title(f"{file_path.name}: first {num_events_to_read} events")
plt.xlabel("x")
plt.ylabel("y")
plt.legend()
plt.show()