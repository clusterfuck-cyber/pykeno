#!/bin/bash

# This script automates the process of running the Keno analysis script
# for several different combination sizes and aggregates the results into
# a single, timestamped file.

# --- Configuration ---
# List the combination sizes you want to analyze, separated by spaces.
SIZES_TO_PROCESS="3 4 5 6"

# Number of top combinations to find for each size.
TOP_N=10

# Set to the name of the Python script to execute.
PYTHON_SCRIPT="all-gemini.py"

# --- Script Execution ---

# Exit immediately if a command exits with a non-zero status.
# Treat unset variables as an error.
# The pipeline's return status is the value of the last command to exit with a
# non-zero status, or zero if no command exited with a non-zero status.
set -euo pipefail

# Create a timestamp for the output file
TIMESTAMP=$(date +"%Y-%m-%d_%H-%M-%S")
OUTPUT_DIR="results"
RESULTS_FILE="$OUTPUT_DIR/keno_top_combinations_${TIMESTAMP}.txt"

# Create the output directory if it doesn't exist
mkdir -p "$OUTPUT_DIR"

# --- Main Logic ---

echo "Starting Keno combinations analysis at $(date)"
echo "Results will be saved to: $RESULTS_FILE"

# Create the results file and add a header
{
    echo "===== KENO TOP COMBINATIONS ANALYSIS - $(date) ====="
    echo
} > "$RESULTS_FILE"

# Loop through each specified combination size
for size in $SIZES_TO_PROCESS; do
    echo "----------------------------------------"
    echo "Processing combinations of size $size..."
    echo "----------------------------------------"
    
    # Define the command to run
    CMD="python $PYTHON_SCRIPT -s $size -t $TOP_N -v"
    echo "Running: $CMD"
    
    # Create a temporary file to capture the script's output
    # This is safer than relying on complex stream parsing in case of errors
    TEMP_FILE=$(mktemp)
    
    # Execute the python script. Its output (stdout) is sent to the terminal
    # and also captured in the temporary file. Errors (stderr) go to the terminal.
    if ! $CMD | tee "$TEMP_FILE"; then
        echo "Error running script for size $size. See output above." >&2
        rm "$TEMP_FILE"
        exit 1
    fi
    
    # Append a section header for the current size to the main results file
    {
        echo
        echo "======== COMBINATIONS OF SIZE $size ========"
        echo
    } >> "$RESULTS_FILE"
    
    # Extract only the final results table from the temporary file's contents
    # and append it to the main results file. This makes the final log clean.
    # This looks for the line starting with "Top", and then the header, separator,
    # and all data lines (starting with a digit).
    awk '
        /^Top/ { print; getline; print; getline; print; getline; print; next } 
        /^Rank/ { print; next } 
        /^-/ { print; next } 
        /^[[:space:]]*[0-9]/ { print } 
    ' "$TEMP_FILE" >> "$RESULTS_FILE"
    
    # Clean up the temporary file
    rm "$TEMP_FILE"
    
    echo "Completed size $size at $(date)"
    echo
done

echo "All analyses completed successfully at $(date)"
echo "Final results have been saved to: $RESULTS_FILE"

exit 0
