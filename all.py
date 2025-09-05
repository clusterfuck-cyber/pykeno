import numpy as np
from datetime import datetime
import os
import locale
import sys
import itertools
import argparse
import heapq  # For min-heap implementation
import multiprocessing as mp
from functools import partial
import math

# Import required modules from the existing codebase
try:
    from etc import globales
    from libs import utils
    from libs import sql_get_draws
except ImportError as e:
    print(f"Error importing required modules: {e}")
    print("Make sure you're running this script from the correct directory")
    sys.exit(1)

# Set locale
try:
    locale.setlocale(locale.LC_TIME, 'fr_FR')
except locale.Error:
    try:
        locale.setlocale(locale.LC_TIME, 'fr_FR.UTF-8')
    except locale.Error:
        print("Warning: Could not set French locale. Using system default.")

# Set random seed for reproducibility
np.random.seed(42)

def calculate_ball_properties(draws_without_date, num_samples):
    """Calculate ball properties using the logic from m004.py"""
    all_ball_values = range(1, 71)
    ball_properties = {ball_value: {'ecart': 0, 'frequence': 0, 'adjacent_score': 0} for ball_value in all_ball_values}
    scores = {ball: 0 for ball in all_ball_values}

    # Calculate adjacent scores
    for age, draw in enumerate(draws_without_date):
        sorted_draw = sorted(draw)
        group_start = sorted_draw[0]
        group_end = sorted_draw[0]
        group_count = 1

        for i in range(1, len(sorted_draw)):
            if sorted_draw[i] == sorted_draw[i - 1] + 1:
                group_end = sorted_draw[i]
                group_count += 1
            else:
                if group_count > 1:
                    score_update = (2 ** group_count) / (2 ** (age + 2))
                    candidate_left = group_start - 1
                    if candidate_left in scores:
                        scores[candidate_left] += score_update
                    candidate_right = group_end + 1
                    if candidate_right in scores and candidate_right <= max(all_ball_values):
                        scores[candidate_right] += score_update
                group_start = sorted_draw[i]
                group_end = sorted_draw[i]
                group_count = 1

        if group_count > 1:
            score_update = (2 ** group_count) / (2 ** (age + 2))
            candidate_left = group_start - 1
            if candidate_left in scores:
                scores[candidate_left] += score_update
            candidate_right = group_end + 1
            if candidate_right in scores and candidate_right <= max(all_ball_values):
                scores[candidate_right] += score_update

    # Update ball properties with scores
    for ball in scores:
        ball_properties[ball]['adjacent_score'] += scores[ball]

    # Calculate frequencies
    for draw in draws_without_date:
        for ball in draw:
            ball_properties[ball]['frequence'] += 1

    for i in ball_properties:
        ball_properties[i]['frequence'] = round((ball_properties[i]['frequence'] / num_samples) * 100)

    # Calculate ecart (age)
    for ball_value in all_ball_values:
        last_draw_index = -1
        for i in range(len(draws_without_date) - 1, -1, -1):
            if ball_value in draws_without_date[i]:
                last_draw_index = i
                break
        if last_draw_index == -1:
            ball_properties[ball_value]['ecart'] = len(draws_without_date)
        else:
            ball_properties[ball_value]['ecart'] = len(draws_without_date) - 1 - last_draw_index

    return ball_properties

def calculate_combination_score(combination, ball_properties):
    """Calculate score for a combination using the same logic as m004.py"""
    total_ecart = sum(ball_properties[ball]['ecart'] for ball in combination)
    adjacent_score = sum(ball_properties[ball]['adjacent_score'] for ball in combination)
    frequence = sum(ball_properties[ball]['frequence'] for ball in combination)
    
    # Calculate final score using the same formula
    score = (total_ecart/frequence) * (0.9 + adjacent_score/20)
    
    return {
        'combination': combination,
        'total_ecart': total_ecart,
        'adjacent_score': adjacent_score,
        'frequence': frequence,
        'score': score
    }

def process_combinations_chunk(chunk_index, chunk_size, all_numbers, combination_size, ball_properties, keep_top_n=10, verbose=False):
    """Process a chunk of combinations and return only the top N combinations"""
    # Calculate total combinations
    total_combinations = math.comb(len(all_numbers), combination_size)
    
    # Calculate start and end indices for this chunk
    start_index = chunk_index * chunk_size
    end_index = min((chunk_index + 1) * chunk_size, total_combinations)
    
    if verbose and mp.current_process()._identity[0] == 1:  # Only print from one process
        print(f"Process {mp.current_process()._identity[0]} handling combinations {start_index:,} to {end_index:,}")
    
    # Use a min heap to keep only the top N combinations by score
    # We use negative score because heapq is a min heap, and we want max scores
    top_combinations = []
    
    # Skip to our chunk's starting position
    combinations_iter = itertools.combinations(all_numbers, combination_size)
    for _ in range(start_index):
        try:
            next(combinations_iter)
        except StopIteration:
            return top_combinations  # Return what we have if we've exhausted combinations
    
    # Process our chunk of combinations
    count = 0
    for i, combination in enumerate(combinations_iter):
        if i + start_index >= end_index:
            break
            
        score_data = calculate_combination_score(combination, ball_properties)
          # If we haven't filled our heap yet, add it
        # Add a unique identifier as third element to avoid comparing dictionaries
        unique_id = i + start_index
        if len(top_combinations) < keep_top_n:
            heapq.heappush(top_combinations, (score_data['score'], unique_id, score_data))
        # Otherwise only add if better than the worst we have
        elif score_data['score'] > top_combinations[0][0]:
            heapq.heappushpop(top_combinations, (score_data['score'], unique_id, score_data))
            
        count += 1
        
        # Print progress for the first process only
        if verbose and mp.current_process()._identity[0] == 1 and count % (chunk_size // 10) == 0:
            progress = min(100, (count * 100) // (end_index - start_index))
            print(f"Process {mp.current_process()._identity[0]}: {progress}% complete")
      # Convert the heap to a list of results, sorted by descending score
    # Now extract the score_data (third element) from each heap item
    return [item[2] for item in sorted(top_combinations, key=lambda x: -x[0])]

def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Generate and score Keno combinations')
    parser.add_argument('-s', '--size', type=int, choices=range(2, 8), default=5,
                      help='Size of combinations to generate (2-7)')
    parser.add_argument('-v', '--verbose', action='store_true',
                      help='Enable verbose output with progress updates')
    parser.add_argument('-t', '--top', type=int, default=10,
                      help='Number of top combinations to keep (default: 10)')
    parser.add_argument('-p', '--processes', type=int, default=None,
                      help='Number of processes to use (default: number of CPU cores)')
    args = parser.parse_args()

    try:
        # Get historical data
        draws = sql_get_draws.get_draws(globales.num_samples())
        if not draws:
            print("Error: No historical data retrieved from database")
            return
            
        draws_without_date = np.array(draws)
        draws_without_date = draws_without_date[:, 2:]  # Remove date/time columns

        if args.verbose:
            print(f"Number of historical draws analyzed: {len(draws)}")
            print(f"Last draw date: {draws[-1][0]} {draws[-1][1]}")
            
        # Determine number of processes
        num_processes = args.processes if args.processes else mp.cpu_count()
        if args.verbose:
            print(f"Using {num_processes} processes")

        # Calculate ball properties from historical data
        ball_properties = calculate_ball_properties(draws_without_date, globales.num_samples())

        # Generate all possible combinations
        combination_size = args.size
        all_numbers = list(range(1, 71))  # All possible numbers
        total_combinations = math.comb(len(all_numbers), combination_size)
        
        if args.verbose:
            print(f"\nEvaluating all possible {combination_size}-number combinations...")
            print(f"Total combinations to evaluate: {total_combinations:,}")
            print(f"Keeping top {args.top} combinations")

        # Calculate chunk size for multiprocessing
        chunk_size = max(1000, total_combinations // (num_processes * 10))  # Each process handles multiple chunks
        num_chunks = (total_combinations + chunk_size - 1) // chunk_size
        
        if args.verbose:
            print(f"Splitting work into {num_chunks} chunks of ~{chunk_size:,} combinations each")
        
        # Create partial function with fixed parameters
        process_chunk_partial = partial(
            process_combinations_chunk,
            chunk_size=chunk_size,
            all_numbers=all_numbers,
            combination_size=combination_size,
            ball_properties=ball_properties,
            keep_top_n=args.top,
            verbose=args.verbose
        )
        
        # Process chunks in parallel
        with mp.Pool(num_processes) as pool:
            chunk_results = pool.map(process_chunk_partial, range(num_chunks))
            
        # Merge results from all processes using a heap
        if args.verbose:
            print("\nMerging results from all processes...")
            
        # Flatten results list and keep only top N
        all_results = []
        for result_list in chunk_results:
            all_results.extend(result_list)
        
        # Sort by score and take top N
        top_results = heapq.nlargest(args.top, all_results, key=lambda x: x['score'])
        
        # Print top N results (always shown)
        print(f"\nTop {args.top} combinations ({combination_size} numbers):")
        print("Rank | Combination | Score | Ecart | Adjacent | Frequence")
        print("-" * 60)
        for i, result in enumerate(top_results, 1):
            print(f"{i:4d} | {result['combination']} | {result['score']:.4f} | "
                  f"{result['total_ecart']} | {result['adjacent_score']:.4f} | "
                  f"{result['frequence']:.2f}")

    except Exception as e:
        print(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    # Ensure proper multiprocessing startup on Windows
    mp.freeze_support()
    
    start_time = datetime.now()
    main()
    elapsed_time = datetime.now() - start_time
    if len(sys.argv) > 1 and '-v' in sys.argv:
        print(f"\nExecution time: {elapsed_time}")