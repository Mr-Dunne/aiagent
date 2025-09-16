import os
from dotenv import load_dotenv
from google import genai
import sys
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python_file import schema_run_python_file
from functions.call_function import call_function, AVAILABLE_TOOLS

print(f"sys.argv: {sys.argv}")

if not sys.argv[1:]:
         print("Error: Please provide a prompt as a command-line argument.")
         sys.exit(1)

messages = [
    types.Content(role="user", parts=[types.Part(text=sys.argv[1])]),
]

# Load API Key
load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

def main():

    system_prompt = """
You are a helpful AI coding agent.  I will only ask you about files in the ./calculator directory.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

I encourage you to overwrite files if I ask you to fix something.

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""
    try:
        available_functions = types.Tool(function_declarations = [schema_get_files_info, schema_get_file_content, schema_write_file, schema_run_python_file])

        max_iterations = 20
        current_iterations = 0
    
        while current_iterations < max_iterations:
            current_iterations += 1

            response = client.models.generate_content(
                model = "gemini-2.0-flash-001", 
                contents = messages,
                config = types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt, temperature = 0.1)
                )

            for candidate in response.candidates:
                messages.append(candidate.content)

                if candidate.content.parts[0].function_call:
                    function_call_part = candidate.content.parts[0].function_call
                    verbose_flag = (sys.argv[-1] == "--verbose")
                    
                    # Call the helper function to execute the tool
                    tool_response_content = call_function(function_call_part, verbose=verbose_flag)

                    # Append the tool's result to the message history
                    messages.append(tool_response_content)

                    # Print the tool's result in verbose mode
                    if verbose_flag:
                        print(f"-> {tool_response_content.parts[0].function_response.response}")
            
            if response.text:
                print(response.text)

    except Exception as e:
        print(f"Error during conversation: {e}")

    


## I understand that this is not the most elegant way to do this, but I was having issues with indentation that I couldn't resolve quickly.
## This is a temporary solution that works for now.


if __name__ == "__main__":
    main()
