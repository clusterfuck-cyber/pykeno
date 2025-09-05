import random
import secrets

def modulo_random(max_value):
    # Generate a random number using getrandbits with a bit length larger than max_value
    random_number = secrets.randbits(max_value.bit_length() + 48)
    return random_number % max_value

def modulo_randint(start, end):
    # Generate a random big integer
    big_random_int = secrets.randbits(256)  # You can adjust the number of bits as needed
    # Use modulo to get a number within the desired range
    result = start + (big_random_int % (end - start + 1))
    return result

def modulo_sample(population, k):
    if not 0 <= k <= len(population):
        raise ValueError("Sample larger than population or negative")

    result = []
    population = list(population)
    while len(result) < k:
        idx = enhanced_randbelow(len(population))
        result.append(population.pop(idx))
    return result

def enhanced_randbelow(n):
    if n <= 0:
        raise ValueError("n must be greater than 0")
    
    # Generate a random number less than 10^18
    random_number = secrets.randbelow(10**18)
    
    # Generate a big random integer less than 10^18
    big_random_integer = secrets.randbelow(10**18)
    
    # Calculate the modulo of the random number and the big random integer
    modulo_result = random_number % big_random_integer
    
    # Ensure the result is less than n
    result = modulo_result % n
    
    return result