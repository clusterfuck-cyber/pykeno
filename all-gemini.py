"""
This script analyzes historical Keno draw data to find and score the best
combinations of numbers. It uses multiprocessing to efficiently evaluate a large
number of possibilities based on properties like the frequency of appearance of
numbers, the time since they were last drawn, and their proximity to adjacent
number sequences in past draws.
"""

import argparse
import heapq
import itertools
import locale
import math
import multiprocessing as mp
import sys
from datetime import datetime
from functools import partial
from typing import List, Dict, Any, Tuple, Iterator

import numpy as np

# Import required modules from the existing codebase
try:
    from etc import globales
    from libs import sql_get_draws
except ImportError as e:
    print(f"Error importing required modules: {e}", file=sys.stderr)
    print("Make sure you're running this script from the project's root directory.", file=sys.stderr)
    sys.exit(1)

# Set locale for date formatting
try:
    locale.setlocale(locale.LC_TIME, 'fr_FR.UTF-8')
except locale.Error:
    print("Warning: Could not set French locale 'fr_FR.UTF-8'. Using system default.", file=sys.stderr)

# Set a fixed random seed for reproducibility of any stochastic processes
np.random.seed(42)

# Define type aliases for clarity
BallValue = int
Draw = List[BallValue]
BallProperties = Dict[BallValue, Dict[str, float]]
Combination = Tuple[BallValue, ...]
ScoreData = Dict[str, Any]


def _calculate_adjacent_scores(draws: List[Draw], all_ball_values: range) -> Dict[BallValue, float]:
    """
    Calculates a score for each ball based on its proximity to consecutive
    number groups in past draws. The more recent and longer the group, the
    higher the score assigned to the numbers adjacent to that group.
    """
    scores: Dict[BallValue, float] = {ball: 0.0 for ball in all_ball_values}
    max_ball = max(all_ball_values)

    for age, draw in enumerate(draws):
        sorted_draw = sorted(draw)
        group_start = 0
        
        if not sorted_draw:
            continue

        i = 0
        while i < len(sorted_draw):
            group_start = sorted_draw[i]
            group_end = group_start
            j = i + 1
            while j < len(sorted_draw) and sorted_draw[j] == group_end + 1:
                group_end = sorted_draw[j]
                j += 1
            
            group_count = (group_end - group_start) + 1

            if group_count > 1:
                # Score decays with age of the draw
                score_update = (2 ** group_count) / (2 ** (age + 2))
                
                # Award score to the number to the left of the group
                candidate_left = group_start - 1
                if candidate_left in scores:
                    scores[candidate_left] += score_update
                
                # Award score to the number to the right of the group
                candidate_right = group_end + 1
                if candidate_right in scores and candidate_right <= max_ball:
                    scores[candidate_right] += score_update
            
            i = j # Move to the start of the next potential group
            
    return scores


def calculate_ball_properties(draws_without_date: List[Draw], num_samples: int) -> BallProperties:
    """
    Calculates key properties (ecart, frequence, adjacent_score) for each
    ball from 1 to 70 based on historical draw data.
    This version is optimized to perform calculations in a single pass.
    """
    all_ball_values = range(1, 71)
    ball_properties: BallProperties = {
        ball: {'ecart': 0, 'frequence': 0, 'adjacent_score': 0}
        for ball in all_ball_values
    }

    # --- Calculate adjacent scores ---
    adjacent_scores = _calculate_adjacent_scores(draws_without_date, all_ball_values)
    for ball, score in adjacent_scores.items():
        ball_properties[ball]['adjacent_score'] = score

    # --- Calculate frequencies and ecarts in a single pass ---
    num_draws = len(draws_without_date)
    last_seen: Dict[BallValue, int] = {ball: -1 for ball in all_ball_values}
    
    for i, draw in enumerate(draws_without_date):
        for ball in draw:
            if ball in ball_properties:
                ball_properties[ball]['frequence'] += 1
                last_seen[ball] = i

    # Finalize frequency and ecart calculations
    for ball in all_ball_values:
        # Convert frequency count to percentage
        ball_properties[ball]['frequence'] = round((ball_properties[ball]['frequence'] / num_samples) * 100)
        
        # Calculate ecart (age)
        if last_seen[ball] == -1:
            ball_properties[ball]['ecart'] = num_draws  # Never seen
        else:
            ball_properties[ball]['ecart'] = num_draws - 1 - last_seen[ball]

    return ball_properties


def calculate_combination_score(combination: Combination, ball_properties: BallProperties) -> ScoreData:
    """
    Calculates a score for a given combination of numbers based on their
    pre-calculated properties.
    """
    total_ecart = sum(ball_properties[ball]['ecart'] for ball in combination)
    adjacent_score = sum(ball_properties[ball]['adjacent_score'] for ball in combination)
    frequence = sum(ball_properties[ball]['frequence'] for ball in combination)
    
    # Avoid division by zero if frequency sum is 0
    if frequence == 0:
        score = float('inf') # Or some other large number to signify high priority
    else:
        score = (total_ecart / frequence) * (0.9 + adjacent_score / 20)
    
    return {
        'combination': combination,
        'total_ecart': total_ecart,
        'adjacent_score': adjacent_score,
        'frequence': frequence,
        'score': score
    }


def process_combinations_chunk(
    chunk_index: int,
    chunk_size: int,
    all_numbers: List[BallValue],
    combination_size: int,
    ball_properties: BallProperties,
    keep_top_n: int = 10,
    verbose: bool = False
) -> List[ScoreData]:
    """
    Processes a specific chunk of all possible combinations, calculates their
    scores, and returns the top N highest-scoring combinations within that chunk.
    Uses a min-heap for memory-efficient tracking of top combinations.
    """
    start_index = chunk_index * chunk_size
    
    if verbose and mp.current_process()._identity[0] == 1:
        total_combinations = math.comb(len(all_numbers), combination_size)
        end_index = min((chunk_index + 1) * chunk_size, total_combinations)
        print(f"Process {mp.current_process()._identity[0]} handling combinations {start_index:,} to {end_index:,}")

    # Use a min-heap to keep only the top N combinations by score.
    # We store (-score, id, data) because heapq is a min-heap.
    top_combinations_heap: List[Tuple[float, int, ScoreData]] = []
    
    # Create an iterator for all combinations and slice it to get our chunk
    combinations_iter: Iterator[Combination] = itertools.combinations(all_numbers, combination_size)
    chunk_iter: Iterator[Combination] = itertools.islice(combinations_iter, start_index, start_index + chunk_size)
    
    for i, combination in enumerate(chunk_iter):
        score_data = calculate_combination_score(combination, ball_properties)
        
        # Use a unique ID to prevent heapq from comparing dictionaries in case of a tie
        unique_id = start_index + i
        
        if len(top_combinations_heap) < keep_top_n:
            heapq.heappush(top_combinations_heap, (score_data['score'], unique_id, score_data))
        elif score_data['score'] > top_combinations_heap[0][0]:
            heapq.heappushpop(top_combinations_heap, (score_data['score'], unique_id, score_data))
            
    # Extract the ScoreData from the heap and return as a sorted list
    return [item[2] for item in sorted(top_combinations_heap, key=lambda x: x[0], reverse=True)]


def main() -> None:
    """
    Main function to orchestrate the fetching of data, processing of
    combinations, and printing of results.
    """
    parser = argparse.ArgumentParser(description='Generate and score Keno combinations using historical data.')
    parser.add_argument('-s', '--size', type=int, choices=range(2, 8), default=5,
                        help='Size of combinations to generate (2-7, default: 5)')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='Enable verbose output with progress updates')
    parser.add_argument('-t', '--top', type=int, default=10,
                        help='Number of top combinations to keep and display (default: 10)')
    parser.add_argument('-p', '--processes', type=int, default=None,
                        help='Number of processes to use (default: all available CPU cores)')
    args = parser.parse_args()

    try:
        # Get historical data from the database
        draws = sql_get_draws.get_draws(globales.num_samples())
        if not draws:
            print("Error: No historical data retrieved from the database.", file=sys.stderr)
            return
            
        # Strip date/time columns, keeping only the numbers
        draws_without_date: List[Draw] = [list(map(int, r[2:])) for r in draws]

        if args.verbose:
            print(f"Number of historical draws analyzed: {len(draws)}")
            print(f"Last draw date: {draws[-1][0]} {draws[-1][1]}")
            
        # Determine the number of parallel processes to use
        num_processes = args.processes if args.processes is not None else mp.cpu_count()
        if args.verbose:
            print(f"Using {num_processes} processes for computation.")

        # Calculate ball properties from historical data
        ball_properties = calculate_ball_properties(draws_without_date, globales.num_samples())

        # Set up for combination generation
        combination_size = args.size
        all_numbers = list(range(1, 71))
        total_combinations = math.comb(len(all_numbers), combination_size)
        
        if args.verbose:
            print(f"\nEvaluating all possible {combination_size}-number combinations...")
            print(f"Total combinations to evaluate: {total_combinations:,}")
            print(f"Keeping the top {args.top} combinations from each process chunk.")

        # Define chunk size for multiprocessing
        # We aim for a reasonable number of chunks to distribute the work effectively.
        chunks_per_process = 10
        num_chunks = num_processes * chunks_per_process
        chunk_size = (total_combinations + num_chunks - 1) // num_chunks
        
        if args.verbose:
            print(f"Splitting work into {num_chunks} chunks of ~{chunk_size:,} combinations each.")
        
        # Create a partial function with fixed parameters for multiprocessing
        process_chunk_partial = partial(
            process_combinations_chunk,
            chunk_size=chunk_size,
            all_numbers=all_numbers,
            combination_size=combination_size,
            ball_properties=ball_properties,
            keep_top_n=args.top,
            verbose=args.verbose
        )
        
        # Process all chunks in parallel using a process pool
        with mp.Pool(num_processes) as pool:
            chunk_results = pool.map(process_chunk_partial, range(num_chunks))
            
        # Merge and find the final top N results from all chunks
        if args.verbose:
            print("\nMerging results from all processes...")
            
        # Flatten the list of lists into a single list of results
        all_top_results = [result for sublist in chunk_results for result in sublist]
        
        # Use heapq.nlargest to efficiently find the overall top N combinations
        final_top_results = heapq.nlargest(args.top, all_top_results, key=lambda x: x['score'])
        
        # Print the final results table
        print(f"\nTop {args.top} combinations ({combination_size} numbers):")
        print("Rank | Combination | Score | Ecart | Adjacent | Frequence")
        print("-" * 65)
        for i, result in enumerate(final_top_results, 1):
            combo_str = str(result['combination'])
            print(f"{i:4d} | {combo_str:<25} | {result['score']:<7.4f} | "
                  f"{result['total_ecart']:<5} | {result['adjacent_score']:<8.4f} | "
                  f"{result['frequence']:<9.2f}")

    except Exception as e:
        print(f"An unexpected error occurred: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    # This is necessary for multiprocessing to work correctly on some platforms
    mp.freeze_support()
    
    start_time = datetime.now()
    main()
    elapsed_time = datetime.now() - start_time
    
    # Only show execution time if verbose flag is present
    if '-v' in sys.argv or '--verbose' in sys.argv:
        print(f"\nExecution time: {elapsed_time}")
