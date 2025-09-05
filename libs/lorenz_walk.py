import numpy as np
from libs import modulo
import random

def lorenz_attractor(x0, y0, z0, num_steps, dt=0.01, sigma=10, beta=8/3, rho=28):
    xs = np.empty(num_steps + 1)
    ys = np.empty(num_steps + 1)
    zs = np.empty(num_steps + 1)
    xs[0], ys[0], zs[0] = x0, y0, z0
    
    for i in range(num_steps):
        x_dot = sigma * (ys[i] - xs[i])
        y_dot = xs[i] * (rho - zs[i]) - ys[i]
        z_dot = xs[i] * ys[i] - beta * zs[i]
        xs[i + 1] = xs[i] + (x_dot * dt)
        ys[i + 1] = ys[i] + (y_dot * dt)
        zs[i + 1] = zs[i] + (z_dot * dt)
    
    return xs, ys, zs

def random_walk_from_lorenz(num_steps=1000, step_size=1, skip_steps=0):
    x0, y0, z0 = 0.0, 1.0, 1.05
    xs, ys, zs = lorenz_attractor(x0, y0, z0, num_steps * (skip_steps + 1))

    walk = np.zeros(num_steps)
    position = 0

    for i in range(1, num_steps):
        # Use the Lorenz attractor values with skipping
        step_index = i * (skip_steps + 1)
        step = np.sign(xs[step_index] - xs[step_index - 1]) * step_size
        position += step
        walk[i] = position

    return walk

import numpy as np
import itertools

def combinations_from_random_walk(elements, combination_size, num_steps):
    # Generate a random walk sequence
    walk = random_walk_from_lorenz(num_steps)  # Removed max_index argument

    # Use the random walk to select indices and generate combinations
    selected_indices = set(walk[:combination_size])
    selected_elements = [elements[i] for i in selected_indices]

    # Generate combinations from the selected elements
    return list(itertools.combinations(selected_elements, combination_size))