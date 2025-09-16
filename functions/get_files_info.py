import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    """
    Retrieves and formats information for all files and directories 
    within a specified relative path, ensuring the path stays within 
    the working_directory boundaries.
    """
    try:
        # Step 1: Join the working directory and the given relative directory
        full_path = os.path.join(working_directory, directory)
        
        # Step 2: Convert both paths to absolute paths for comparison
        abs_working_dir = os.path.abspath(working_directory)
        abs_full_path = os.path.abspath(full_path)
        
        # Step 3: Validate that the resolved path is within the working_directory
        if not abs_full_path.startswith(abs_working_dir):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
            
        # Step 4: Validate that the path points to a directory
        if not os.path.isdir(abs_full_path):
            return f'Error: "{directory}" is not a directory'

        # Step 5: Build the output string for the directory's contents
        output_lines = []
        for entry_name in os.listdir(abs_full_path):
            entry_path = os.path.join(abs_full_path, entry_name)
            is_dir = os.path.isdir(entry_path)
            
            # Use os.path.getsize only for files to avoid an OSError
            file_size = os.path.getsize(entry_path) if os.path.isfile(entry_path) else 0
            
            output_lines.append(f"- {entry_name}: file_size={file_size} bytes, is_dir={is_dir}")
            
        return "\n".join(output_lines)
        
    except Exception as e:
        return f"Error: An unexpected error occurred: {e}"
    
