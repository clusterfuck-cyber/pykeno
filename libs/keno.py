class Keno:
    # Static variables
    def num_simulations():
        return 600
    def num_results():
        return 5
    def num_samples():
        return 28
    def comb_sizes():
        return [4]
    def default_num_sims_per_comb_size():
        return {
            (3) : 10000000,
            (4) :  5000000,
            (5) :  1000000
        }
    def pool_size():
        return 70

    def num_draws():
        return 20

    gains = {
        (10, 10): 2000000, (9, 10): 2000, (8, 10): 100, (7, 10): 10,
        (6, 10): 5, (5, 10): 2, (0, 10): 2, (9, 9): 40000, (8, 9): 100,
        (7, 9): 20, (6, 9): 8, (5, 9): 2, (4, 9): 1, (0, 9): 1,
        (8, 8): 8000, (7, 8): 100, (6, 8): 30, (5, 8): 5, (0, 8): 2,
        (7, 7): 300, (6, 7): 70, (5, 7): 5, (4, 7): 2, (6, 6): 900,
        (5, 6): 20, (4, 6): 3, (5, 5): 80, (4, 5): 10, (3, 5): 2,
        (4, 4): 50, (3, 4): 5, (3, 3): 10, (2, 3): 2, (2, 2): 6
    }

    # Database connection parameters
    db_config = {
        'user': 'root',
        'password': '',
        'host': '127.0.0.1',
        'database': 'keno'
    }

    @staticmethod
    def get_db_config():
        return Keno.db_config

    @staticmethod
    def simulate_keno_draw():
        import random
        # Use random.sample to draw unique balls
        return set(random.sample(range(1, Keno.pool_size + 1), Keno.num_draws()))



"""# Example usage
print(f"Number of simulations: {Keno.num_simulations}")
print(f"Database config: {Keno.get_db_config()}")
draw = Keno.simulate_keno_draw()
print(f"Keno Draw: {sorted(draw)}")
"""