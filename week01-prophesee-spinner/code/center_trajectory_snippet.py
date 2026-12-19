#use after get the events

#calculate event center every time window

time_window_us = 5000   # 5 ms

time_edges = np.arange(
    t_relative.min(),
    t_relative.max() + time_window_us,
    time_window_us
)

center_x_list = []
center_y_list = []
center_t_list = []
event_count_list = []

for i in range(len(time_edges) - 1):
    start_t = time_edges[i]
    end_t = time_edges[i + 1]

    # select current events
    time_mask = (t_relative >= start_t) & (t_relative < end_t)

    x_bin = x[time_mask]
    y_bin = y[time_mask]
    p_bin = p[time_mask]

    # if this window doesn't have events, then skip
    if len(x_bin) == 0:
        continue

    #keep safe
    valid = (
        (x_bin >= 0) & (x_bin < width) &
        (y_bin >= 0) & (y_bin < height)
    )

    x_valid = x_bin[valid]
    y_valid = y_bin[valid]

    if len(x_valid) == 0:
        continue

    # calculate the center
    center_x = x_valid.mean()
    center_y = y_valid.mean()
    center_t = (start_t + end_t) / 2

    center_x_list.append(center_x)
    center_y_list.append(center_y)
    center_t_list.append(center_t)
    event_count_list.append(len(x_valid))


print("Number of centers:", len(center_x_list))

for i in range(len(center_x_list)):
    print(
        f"Window {i}: "
        f"t={center_t_list[i]:.0f} us, "
        f"center=({center_x_list[i]:.1f}, {center_y_list[i]:.1f}), "
        f"events={event_count_list[i]}"
    )