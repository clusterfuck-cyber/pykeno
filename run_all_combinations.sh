#!/bin/bash

# Create a timestamp for the output files
TIMESTAMP=$(date +"%Y-%m-%d_%H-%M-%S")
OUTPUT_DIR="results"
SINGLE_RESULTS_FILE="$OUTPUT_DIR/keno_top_combinations_${TIMESTAMP}.txt"

# Create output directory if it doesn't exist
mkdir -p $OUTPUT_DIR

echo "Starting Keno combinations analysis at $(date)"
echo "Results will be saved to: $SINGLE_RESULTS_FILE"

# Create the results file and add header
echo "===== KENO TOP COMBINATIONS ANALYSIS - $(date) =====" > "$SINGLE_RESULTS_FILE"
echo "" >> "$SINGLE_RESULTS_FILE"

# Run all.py with different combination sizes
for size in 3 4 5 6
do
    echo "----------------------------------------"
    echo "Processing combinations of size $size..."
    echo "----------------------------------------"
    
    echo "Running: python all.py -s $size -t 10 -v"
    
    # Run the script with verbose output to terminal
    # Use a temporary file to capture output
    TEMP_FILE=$(mktemp)
    python all.py -s $size -t 10 -v | tee "$TEMP_FILE"
    
    # Extract only the results section and append to the single results file
    echo "" >> "$SINGLE_RESULTS_FILE"
    echo "======== COMBINATIONS OF SIZE $size ========" >> "$SINGLE_RESULTS_FILE"
    echo "" >> "$SINGLE_RESULTS_FILE"
    
    # More robust extraction of the results table
    # First find the "Top" line and include it
    grep -A 100 "^Top" "$TEMP_FILE" | head -n 1 >> "$SINGLE_RESULTS_FILE"
    # Then find and include the "Rank |" header line 
    grep "^Rank" "$TEMP_FILE" >> "$SINGLE_RESULTS_FILE"
    # Then include the separator line
    grep "^-" "$TEMP_FILE" >> "$SINGLE_RESULTS_FILE"
    # Finally include all result lines (those starting with spaces followed by a digit)
    grep -E '^ *[0-9]' "$TEMP_FILE" >> "$SINGLE_RESULTS_FILE"
    echo "" >> "$SINGLE_RESULTS_FILE"
    
    # Clean up temp file
    rm "$TEMP_FILE"
    
    echo "Completed size $size at $(date)"
    echo ""
done

echo "All analyses completed at $(date)"
echo "Results saved to: $SINGLE_RESULTS_FILE"