import secrets

def modulo_random(max_value):
    # Generate a secure random number using secrets
    random_number = secrets.randbits(max_value.bit_length() + 11)
    # Apply modulo operation to get a number within the range
    return random_number % max_value

def modulo_choice(sequence, num_samples=1):
    # Ensure the number of samples requested does not exceed the sequence length
    num_samples = min(num_samples, len(sequence))
    # Generate secure random integers and use modulo to select elements
    samples = []
    for _ in range(num_samples):
        big_random_int = secrets.randbits(128)  # Generate a secure big random integer
        index = big_random_int % len(sequence)  # Use modulo to get an index within bounds
        samples.append(sequence[index])
    return samples

def modulo_randint(start, end):
    # Generate a secure random big integer
    big_random_int = secrets.randbits(128)  # You can adjust the number of bits as needed
    # Use modulo to get a number within the desired range
    result = start + (big_random_int % (end - start + 1))
    return result

def modulo_sample(range_start, range_end, sample_size):
    selected_numbers = set()
    while len(selected_numbers) < sample_size:
        # Generate a secure random big integer
        big_random_int = secrets.randbits(128)  # You can adjust the number of bits as needed
        # Use modulo to get a number within the desired range
        number = range_start + (big_random_int % (range_end - range_start + 1))
        selected_numbers.add(number)
    return list(selected_numbers)

def modulo_sample_array(array, sample_size):
    selected_elements = set()
    array_length = len(array)
    
    while len(selected_elements) < sample_size:
        # Generate a secure random big integer
        big_random_int = secrets.randbits(128)
        # Use modulo to get an index within the array
        index = big_random_int % array_length
        selected_elements.add(array[index])
    
    return list(selected_elements)

def modulo_sample_balls(sample_size):
    selected_numbers = set()
    while len(selected_numbers) < sample_size:
        # Generate a secure random big integer
        big_random_int = secrets.randbits(128)  # You can adjust the number of bits as needed
        # Use modulo to get a number within the desired range
        number = 1 + (big_random_int % 70)
        selected_numbers.add(number)
    return list(selected_numbers)
