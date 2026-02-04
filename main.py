import os
import argparse
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function


def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("API_KEY not found in environment variables")

    client = genai.Client(api_key=api_key)

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    for i in range(20):
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")

        response = generate_content(client, messages, args.verbose)

        if response.candidates:
            for candidate in response.candidates:
                if candidate.content:
                    messages.append(candidate.content)

        if not response.function_calls:
            print("Response:")
            print(response.text)
            return

        function_responses = []
        for function_call in response.function_calls:
            function_call_result = call_function(function_call, args.verbose)
            if function_call_result.parts is None:
                raise Exception("Function call response has no parts")
            if function_call_result.parts[0].function_response is None:
                raise Exception("Function call response part has no response")
            if function_call_result.parts[0].function_response.response is None:
                raise Exception("Function call response has no result")
            function_responses.append(function_call_result.parts[0])
            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")

        messages.append(types.Content(role="function", parts=function_responses))

    print("Error: Reached maximum iterations (20) without a final response.")
    sys.exit(1)


def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=[available_functions],
            temperature=0,
        ),
    )

    if verbose:
        metadata = response.usage_metadata
        if metadata is None:
            raise RuntimeError("Usage metadata is missing in the response")
        print(
            f"Prompt tokens: {metadata.prompt_token_count}\nResponse tokens: {metadata.candidates_token_count}"
        )

    return response


if __name__ == "__main__":
    main()
