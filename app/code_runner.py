import subprocess
import tempfile
import os
import sys

def run_code(user_code: str):
    """
    Safely executes user-submitted Python code in a separate process.
    Returns a tuple: (output, error, return_code).
    """
    # Create a temporary file to write the user's code
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as tmp_file:
        tmp_file.write(user_code)
        filepath = tmp_file.name

    try:
        # Get the path to the python executable of the current virtual environment
        python_executable = sys.executable

        # Execute the file using the specific python from our venv
        process = subprocess.run(
            [python_executable, filepath],
            capture_output=True,
            text=True,
            timeout=5  # Add a timeout for safety
        )
        output = process.stdout.strip()
        error = process.stderr.strip()
        return output, error, process.returncode
    except subprocess.TimeoutExpired:
        return "", "Your code took too long to run! (Timeout).", 1
    finally:
        # Clean up the temporary file
        os.remove(filepath)

