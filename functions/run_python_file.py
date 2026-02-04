import os
import subprocess
from google.genai import types


def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_file = (
            os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
        )
        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory.'

        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target_file.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file]
        command.extend(args or [])
        subprocess_result = subprocess.run(
            command, cwd=working_dir_abs, capture_output=True, text=True, timeout=30
        )
        output_string = []
        if subprocess_result.returncode != 0:
            output_string.append(
                f"Error: Process exited with code {subprocess_result.returncode}"
            )
        if subprocess_result.stdout == "" and subprocess_result.stderr == "":
            output_string.append("No output produced")
        else:
            if subprocess_result.stdout:
                output_string.append(f"STDOUT:\n{subprocess_result.stdout}")
            if subprocess_result.stderr:
                output_string.append(f"STDERR:\n{subprocess_result.stderr}")

        return "\n".join(output_string)

    except Exception as e:
        return f"Error: {e}"


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Specify a python file to run in the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Directory path to the python file to run, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="List of arguments to pass to the python file",
            ),
        },
    ),
)
