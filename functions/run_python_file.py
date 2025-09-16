import os
import subprocess
import sys
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file in the specified working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The Python file to execute, relative to the working directory.",
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=[]):

    # Setup
    try:
        full_path = os.path.join(working_directory, file_path)
        abs_working_dir = os.path.abspath(working_directory)
        abs_full_path = os.path.abspath(full_path)

        # Security Checks
        if not abs_full_path.startswith(abs_working_dir):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.exists(abs_full_path):
            return f'Error: File "{file_path}" not found.'      

        if not os.path.isfile(abs_full_path):
            return f'Error: "{file_path}" is not a file'
        
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        
        
        

        # Working Part
        command = [sys.executable, abs_full_path]
        command.extend(args)
        
        completed_process = subprocess.run(
            args=command,
            timeout=30,
            capture_output=True,
            cwd=working_directory,
            text=True
            )
        
        if completed_process.returncode != 0:
            return f"Process exited with {completed_process.returncode}"
        if not completed_process.stdout and not completed_process.stderr:
            return "No output produced."
        return f"STDOUT: {completed_process.stdout} \nSTDERR: {completed_process.stderr}"
        
    except subprocess.TimeoutExpired:
        return f"Error: Execution of {file_path} timed out after 30 seconds."
    except Exception as e:
        return f"Error: An unexpected error occurred: {e}"

