import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np


def visualize_sphere(points, subtitle, probability, title, i):
    fig = plt.figure(title)
    ax = fig.add_subplot(111, projection='3d')
    ax.scatter(points[:, 0], points[:, 1], points[:, 2], c='b', label='Numbers')
    
    # Add combination and probability text at the bottom of the plot
    plt.figtext(0.5, 0.01, f"{subtitle}\nProbabilité : {probability:.10f}", ha='center', fontsize=10)

    plt.legend()
    plt.show(block=True)


def create_plot_from_points(points, subtitle, probability, title, i):
    fig = plt.figure(title)
    ax = fig.add_subplot(111, projection='3d')
    ax.scatter(points[:, 0], points[:, 1], points[:, 2], c='b', label='Numbers')
    # Add combination and probability text at the bottom of the plot
    plt.figtext(0.5, 0.01, f"n°{i} : {subtitle}\nProbabilité : {probability:.10f}", ha='center', fontsize=10)
    return fig  # Ensure the figure is returned

def project_to_sphere(numbers,max_number):
    """
    Projects a list of numbers onto a sphere using spherical coordinates.
    """
    # Normalize numbers to the range [0, 1]
    normalized_numbers = np.array(numbers) / max_number

    radius = np.mean(normalized_numbers)
    
    # Calculate angles for spherical coordinates
    phi = normalized_numbers * np.pi  # Scale to [0, π]
    """   np.linspace(0, np.pi, MAX_COMBINATION_SIZE)
    """

    theta = normalized_numbers * 2 * np.pi  # Scale to [0, 2π]
    
    # Convert spherical coordinates to Cartesian coordinates
    x = radius * np.sin(phi) * np.cos(theta)

    y = radius * np.sin(phi) * np.sin(theta)

    z = radius * np.cos(phi)
    
    return np.vstack((x, y, z)).T
