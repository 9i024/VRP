#!/bin/bash

# --- Configuration ---
PYTHON_SCRIPT="vrpfinal.py" # Make sure this matches your Python script name
TESTCASE_DIR="example_testcases"
INPUT_PATTERN="*.in"

# --- Initialization ---
total_distance=0
total_runtime=0.0
file_count=0
error_occurred=0

echo "Starting test runs..."

# --- Loop using Process Substitution to avoid subshell scope issues ---
while IFS= read -r infile; do
    if [ ! -f "$infile" ]; then
        continue # Skip if not a file
    fi

    file_count=$((file_count + 1))
    basename_in=$(basename "$infile")
    temp_stderr_file="temp_stderr.txt"

    echo "Running: $PYTHON_SCRIPT < $infile"

    # --- Execute Python script ---
    python3 "$PYTHON_SCRIPT" < "$infile" > /dev/null 2> "$temp_stderr_file"
    exit_code=$?

    # --- Check Python script exit code ---
    if [ $exit_code -ne 0 ]; then
         echo "  ERROR: Python script exited with code $exit_code for $infile"
         error_occurred=1
    else
         # --- Parse stderr for distance and runtime ---
         # Use grep -o to extract only the number, more robust
         # Adjust patterns if output format differs slightly
         distance=$(grep "Total Distance:" "$temp_stderr_file" | grep -oE '[0-9]+')
         runtime=$(grep "Runtime:" "$temp_stderr_file" | grep -oE '[0-9]+\.[0-9]+') # Capture float

         # --- Validation and Aggregation ---
         # Check if both variables contain numbers
         if [[ "$distance" =~ ^[0-9]+$ && "$runtime" =~ ^[0-9]+\.?[0-9]*$ ]]; then
             echo "  Distance: $distance, Runtime: $runtime s"
             # Add integer distance
             total_distance=$((total_distance + distance))
             # Use awk for floating point runtime addition
             total_runtime=$(awk -v current_total="$total_runtime" -v increment="$runtime" 'BEGIN {printf "%.8f", current_total + increment}')
         else
             echo "  ERROR: Could not parse distance/runtime from stderr for $infile"
             # You might want to view temp_stderr_file here if errors persist
             # cat "$temp_stderr_file"
             error_occurred=1
         fi
         # Ensure correct 'if/then/else/fi' structure here
    fi # This 'fi' closes the 'if [ $exit_code -ne 0 ]' block

    # Clean up temporary file
    rm "$temp_stderr_file"
    echo "--------------------"

done < <(find "$TESTCASE_DIR" -maxdepth 1 -name "$INPUT_PATTERN") # Use process substitution

# --- Print final results ---
# This part should now reflect the accumulated values correctly
echo "Finished $file_count test runs."

if [ $error_occurred -eq 0 ]; then
    echo "===================="
    echo "Overall Total Distance: $total_distance"
    printf "Overall Total Runtime:  %.6f seconds\n" "$total_runtime"
    echo "===================="
else
    echo "Errors occurred during testing. Aggregated results might be incomplete."
fi