import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../etc'))
import globales as globales

def input_integer_with_default(prompt, default_value):
    user_input = input(f"{prompt} [{default_value}]: ")
    if user_input.strip() == "":
        return default_value
    try:
        return int(user_input)
    except ValueError:
        print("Invalid input. Please enter a valid integer.")
        return input_integer_with_default(prompt, default_value)
def get_array():
    values = []
    print("Enter values between 1 and 20. Type 'done' to finish.")

    while True:
        user_input = input("Enter a value: ")

        if user_input.lower() == 'done':
            break

        try:
            value = int(user_input)
            if 1 <= value <= 20:
                values.append(value)
            else:
                print("Please enter a number between 1 and 20.")
        except ValueError:
            print("Invalid input. Please enter a number.")

    return values

def sim_parameters():
    comb_sizes = get_array()
    num_simulations_dict = {}

    # Example setup for num_simulations_dict and comb_sizes
    num_results = input_integer_with_default(
        f"Nombre de résultats souhaités : ", 8
    )

    for size in comb_sizes:
        num_simulations_dict[size] = input_integer_with_default(
            f"Nombre de simulations pour la taille {size} : ", globales.default_sims[size])

    return comb_sizes, num_results, num_simulations_dict