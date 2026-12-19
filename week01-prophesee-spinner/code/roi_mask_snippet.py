# compare ROI and original events
import numpy as np
import matplotlib.pyplot as plt

# after getting the events stream

#set ROI
x_min = 150
x_max = 450
y_min = 50
y_max = 350

#create ROI mask
roi_mask = (
    (x >= x_min) & (x <= x_max) &
    (y >= y_min) & (y <= y_max)
)

# ROI events
x_roi = x[roi_mask]
y_roi = y[roi_mask]
p_roi = p[roi_mask]
t_roi = t_relative[roi_mask]

# comparison of events number
original_count = len(x)
roi_count = len(x_roi)
removed_count = original_count - roi_count

keep_ratio = roi_count / original_count * 100
remove_ratio = removed_count / original_count * 100

print("Original events:", original_count)
print("ROI events:", roi_count)
print("Removed events:", removed_count)
print(f"Keep ratio: {keep_ratio:.2f}%")
print(f"Remove ratio: {remove_ratio:.2f}%")

print("Original x range:", x.min(), x.max())
print("Original y range:", y.min(), y.max())

print("ROI x range:", x_roi.min(), x_roi.max())
print("ROI y range:", y_roi.min(), y_roi.max())


#visualize ROI


fig, axes = plt.subplots(1, 2, figsize=(14, 6))



# left diagram：original events + ROI

axes[0].scatter(
    x[p == 1],
    y[p == 1],
    s=0.2,
    label="ON events"
)

axes[0].scatter(
    x[p == 0],
    y[p == 0],
    s=0.2,
    label="OFF events"
)

# drawing ROI
rect_x = [x_min, x_max, x_max, x_min, x_min]
rect_y = [y_min, y_min, y_max, y_max, y_min]

axes[0].plot(
    rect_x,
    rect_y,
    linewidth=2,
    label="ROI box"
)

axes[0].set_xlim(0, width - 1)
axes[0].set_ylim(height - 1, 0)
axes[0].set_title(f"Before ROI\n{original_count} events")
axes[0].set_xlabel("x")
axes[0].set_ylabel("y")
axes[0].legend()


# right diagram: events after ROI
axes[1].scatter(
    x_roi[p_roi == 1],
    y_roi[p_roi == 1],
    s=0.2,
    label="ON events"
)

axes[1].scatter(
    x_roi[p_roi == 0],
    y_roi[p_roi == 0],
    s=0.2,
    label="OFF events"
)

axes[1].set_xlim(x_min, x_max)
axes[1].set_ylim(y_max, y_min)
axes[1].set_title(f"After ROI\n{roi_count} events")
axes[1].set_xlabel("x")
axes[1].set_ylabel("y")
axes[1].legend()

plt.tight_layout()
plt.show()