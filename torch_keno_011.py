import torch
import torch.nn.functional as F
import numpy as np
from datetime import datetime
import os
import locale
import sys
import itertools
import argparse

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

# Set device
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Set random seed for reproducibility
torch.manual_seed(42)
if torch.cuda.is_available():
    torch.cuda.manual_seed(42)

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

def process_combinations_batch(combinations_batch, ball_properties):
    """Process a batch of combinations in parallel using PyTorch"""
    results = []
    for combination in combinations_batch:
        score_data = calculate_combination_score(combination, ball_properties)
        results.append(score_data)
    return results

def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Generate and score Keno combinations')
    parser.add_argument('-s', '--size', type=int, choices=range(2, 7), default=5,
                      help='Size of combinations to generate (2-6)')
    parser.add_argument('-v', '--verbose', action='store_true',
                      help='Enable verbose output with progress updates')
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
            print(f"Using device: {device}")
            print(f"Number of historical draws analyzed: {len(draws)}")
            print(f"Last draw date: {draws[-1][0]} {draws[-1][1]}")

        # Calculate ball properties from historical data
        ball_properties = calculate_ball_properties(draws_without_date, globales.num_samples())

        # Generate all possible combinations
        combination_size = args.size
        all_numbers = range(1, 71)  # All possible numbers
        total_combinations = sum(1 for _ in itertools.combinations(all_numbers, combination_size))
        
        if args.verbose:
            print(f"\nGenerating and evaluating all possible {combination_size}-number combinations...")
            print(f"Total combinations to evaluate: {total_combinations:,}")

        # Process all combinations without progress bar
        results = []
        batch_size = 10000  # Process combinations in batches
        combinations_processed = 0
        
        # Initialize counters for progress reporting
        total_batches = (total_combinations + batch_size - 1) // batch_size
        current_batch_num = 0
        last_progress_percent = -1
        
        current_batch = []
        for combination in itertools.combinations(all_numbers, combination_size):
            current_batch.append(combination)
            if len(current_batch) >= batch_size:
                batch_results = process_combinations_batch(current_batch, ball_properties)
                results.extend(batch_results)
                combinations_processed += len(current_batch)
                current_batch_num += 1
                
                # Print progress update every ~10% only in verbose mode
                if args.verbose:
                    progress_percent = (combinations_processed * 100) // total_combinations
                    if progress_percent // 10 > last_progress_percent // 10:
                        print(f"Processing: {progress_percent}% complete ({combinations_processed:,}/{total_combinations:,} combinations)")
                        last_progress_percent = progress_percent
                
                current_batch = []
        
        # Process remaining combinations
        if current_batch:
            batch_results = process_combinations_batch(current_batch, ball_properties)
            results.extend(batch_results)
            combinations_processed += len(current_batch)
            if args.verbose:
                print(f"Processing: 100% complete ({combinations_processed:,}/{total_combinations:,} combinations)")

        # Sort results by score
        if args.verbose:
            print("\nSorting results...")
        sorted_results = sorted(results, key=lambda x: x['score'], reverse=True)
        
        # Print top 10 results (always shown)
        print(f"\nTop 10 combinations ({combination_size} numbers):")
        print("Rank | Combination | Score | Ecart | Adjacent | Frequence")
        print("-" * 60)
        for i, result in enumerate(sorted_results[:10], 1):
            print(f"{i:4d} | {result['combination']} | {result['score']:.4f} | "
                  f"{result['total_ecart']} | {result['adjacent_score']:.4f} | "
                  f"{result['frequence']:.2f}")

    except Exception as e:
        print(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    start_time = datetime.now()
    main()
    elapsed_time = datetime.now() - start_time
    if len(sys.argv) > 1 and '-v' in sys.argv:
        print(f"\nExecution time: {elapsed_time}") 