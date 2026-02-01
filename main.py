import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
import prompts
from functions.get_files_info import schema_get_files_info


def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="enable verbose output")
    args = parser.parse_args()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    model_name = "gemini-2.5-flash"
    system_prompt = prompts.system_prompt
    available_functions = types.Tool(
        function_declarations=[schema_get_files_info],
    )

    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("API_KEY not found in environment variables")

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model_name,
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=[available_functions],
            temperature=0,
        ),
    )
    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        metadata = response.usage_metadata
        if metadata is None:
            raise RuntimeError("Usage metadata is missing in the response")
        print(
            f"Prompt tokens: {metadata.prompt_token_count}\nResponse tokens: {metadata.candidates_token_count}"
        )
    if response.function_calls:
        for function_call in response.function_calls:
            print(f"Calling function: {function_call.name}({function_call.args})")
    print(response.text)


if __name__ == "__main__":
    main()
