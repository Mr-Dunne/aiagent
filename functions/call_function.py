from google.genai import types
import os

from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python_file import run_python_file

AVAILABLE_TOOLS = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "write_file": write_file,
        "run_python_file": run_python_file
    }

def call_function(function_call_part, verbose=False):
    function_name = function_call_part.name
    function_args = function_call_part.args
    function_to_call = AVAILABLE_TOOLS[function_name]
    function_args['working_directory'] = "./calculator"
    function_result = function_to_call(**function_args)
    if verbose:
        print(f" - Calling function: {function_call_part.name}({function_call_part.args})")

    else:
        print(f" - Calling function: {function_call_part.name}")


    if function_call_part.name in AVAILABLE_TOOLS:
        

        
        
        
        return types.Content(
            role="tool",
            parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
                    )
                ],
            )
    
        

    return types.Content(
    role="tool",
    parts=[
        types.Part.from_function_response(
            name=function_name,
            response={"error": f"Unknown function: {function_name}"},
        )
    ],
)

