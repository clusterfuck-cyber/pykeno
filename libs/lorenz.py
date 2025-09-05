import numpy as np

def lorenz_attractor(x0, y0, z0, num_steps=10000, dt=0.01, sigma=10, rho=28, beta=8/3):
    xs = np.empty(num_steps + 1)
    ys = np.empty(num_steps + 1)
    zs = np.empty(num_steps + 1)
    xs[0], ys[0], zs[0] = (x0, y0, z0)

    for i in range(num_steps):
        x_dot = sigma * (ys[i] - xs[i])
        y_dot = xs[i] * (rho - zs[i]) - ys[i]
        z_dot = xs[i] * ys[i] - beta * zs[i]
        xs[i + 1] = xs[i] + (x_dot * dt)
        ys[i + 1] = ys[i] + (y_dot * dt)
        zs[i + 1] = zs[i] + (z_dot * dt)

    return xs, ys, zs

# Example usage
# x0, y0, z0 = 0.0, 1.0, 1.05  # Initial conditions
# xs, ys, zs = lorenz_attractor(x0, y0, z0)
