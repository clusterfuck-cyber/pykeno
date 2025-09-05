def max_number():
	return 20

def pool():
	return range(1,max_number()+1)

def num_samples():
	return 28

# Define the default number of simulations for each size
default_sims = {
    2: 305000000,
    3: 49000000,
    4: 8000000,
    5: 2600000,
    6: 870000,
    9: 166000,
    20: 7000000000
}


def multiplicateurs_avec_probabilites():
	return {
	    (10, 10): {'multiplicateur': 2000000, 'probabilite': 1/2147181},
	    (9, 10): {'multiplicateur': 2000, 'probabilite': 1/47238},
	    (8, 10): {'multiplicateur': 100, 'probabilite': 1/2571},
	    (7, 10): {'multiplicateur': 10, 'probabilite': 1/261},
	    (6, 10): {'multiplicateur': 5, 'probabilite': 1/44},
	    (5, 10): {'multiplicateur': 2, 'probabilite': 1/12},
	    (0, 10): {'multiplicateur': 2, 'probabilite': 1/39},
	    (9, 9): {'multiplicateur': 40000, 'probabilite': 1/387197},
	    (8, 9): {'multiplicateur': 100, 'probabilite': 1/10325},
	    (7, 9): {'multiplicateur': 20, 'probabilite': 1/685},
	    (6, 9): {'multiplicateur': 8, 'probabilite': 1/86},
	    (5, 9): {'multiplicateur': 2, 'probabilite': 1/18},
	    (4, 9): {'multiplicateur': 1, 'probabilite': 1/6},
	    (0, 9): {'multiplicateur': 1, 'probabilite': 1/26},
	    (8, 8): {'multiplicateur': 8000, 'probabilite': 1/74941},
	    (7, 8): {'multiplicateur': 100, 'probabilite': 1/2436},
	    (6, 8): {'multiplicateur': 30, 'probabilite': 1/199},
	    (5, 8): {'multiplicateur': 5, 'probabilite': 1/31},
	    (0, 8): {'multiplicateur': 2, 'probabilite': 1/18},
	    (7, 7): {'multiplicateur': 300, 'probabilite': 1/15464},
	    (6, 7): {'multiplicateur': 70, 'probabilite': 1/619},
	    (5, 7): {'multiplicateur': 5, 'probabilite': 1/63},
	    (4, 7): {'multiplicateur': 2, 'probabilite': 1/13},
	    (6, 6): {'multiplicateur': 900, 'probabilite': 1/3383},
	    (5, 6): {'multiplicateur': 20, 'probabilite': 1/169},
	    (4, 6): {'multiplicateur': 3, 'probabilite': 1/22},
	    (5, 5): {'multiplicateur': 80, 'probabilite': 1/781},
	    (4, 5): {'multiplicateur': 10, 'probabilite': 1/50},
	    (3, 5): {'multiplicateur': 2, 'probabilite': 1/9},
	    (4, 4): {'multiplicateur': 50, 'probabilite': 1/189},
	    (3, 4): {'multiplicateur': 5, 'probabilite': 1/16},
	    (3, 3): {'multiplicateur': 10, 'probabilite': 1/48},
	    (2, 3): {'multiplicateur': 2, 'probabilite': 1/6},
	    (2, 2): {'multiplicateur': 6, 'probabilite': 1/13}
	}