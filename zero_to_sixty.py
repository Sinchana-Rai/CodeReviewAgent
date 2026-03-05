import os
import sys
import google.generativeai as genai
from config import Config

#Validating configuration at startup
try:
    Config.validate_config()
    print("Configuration loaded successfully")
except ValueError as e:
    print(f"Configuration error: {e}")
    sys.exit(1)


# Configure Gemini using the Config class
genai.configure(api_key=Config.GEMINI_API_KEY)
model = genai.GenerativeModel(Config.GEMINI_MODEL)

print("API configured successfully")

class InputTooLargeError(ValueError):
    # Raised when submitted code exceeds the configured size limits. 
    def __init__(self, message: str, actual: int, limit: int):
        super().__init__(message)
        self.actual = actual
        self.limit = limit

def validate_input_size(code: str) -> None:
    char_count = len(code)
    line_count = code.count("\n") + 1

    if char_count > Config.MAX_INPUT_CHARS:
        raise InputTooLargeError(
            f"Input too large: {char_count:,} characters "
            f"(limit is {Config.MAX_INPUT_CHARS:,}). "
            "Please submit a smaller code snippet.")

    if line_count > Config.MAX_INPUT_LINES:
        raise InputTooLargeError(
            f"Input too large: {line_count:,} lines "
            f"(limit is {Config.MAX_INPUT_LINES:,}). "
            "Please submit a smaller code snippet.")


def analyze_code(code: str) -> str:

    validate_input_size(code)

    gemini_prompt = f""" You are a code review expert. Analyze this Python code and find:

    1. ERRORS AND BUGS: Syntax errors, logic bugs, potential crashes
    2. INEFFICIENCIES: Slow code, redundant operations, bad algorithms
    3. SECURITY ISSUES: SQL injection, unsafe operations, vulnerabilities

    CODE TO ANALYZE:
    ```python
    {code}
    ```

    For each issue you find, provide:
    - What the problem is
    - Why it's a problem
    - How to fix it

    Give your response in this format:

    ISSUE #1: [Error/Inefficiency/Security]
    Problem: [describe the issue]
    Line: [line number if applicable]
    Fix: [how to solve it]
    Explanation: [why this matters]

    SUMMARY: [Overall assessment of code quality]"""

    print("Analyzing code ... ")
    try:

        response = model.generate_content(
            gemini_prompt,
            generation_config={
                'temperature': Config.TEMPERATURE,
                'max_output_tokens': Config.MAX_OUTPUT_TOKENS
            },
            )

        if not response.text:
            return "Analysis blocked.."
            
        return response.text

    except Exception as e:
        return f"API Error: {str(e)}"
    

def read_from_file(file_path: str) -> str:
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    with open(file_path, 'r') as file:
        return file.read()
    

def read_code_from_interactive_input() -> str:
    print("-" * 60)
    print(" * AI CODE REVIEW AGENT * ")
    print("-" * 60)
    print("Paste your Python code below, then press Enter twice when done:")
    print()
    
    entered_code: list[str] = []
    
    try:
        while True:
            try:
                line = input()
                if line.strip() == ""  and entered_code:
                    break
                entered_code.append(line)
            except EOFError:
                break
        
        return '\n'.join(entered_code)
        
    except KeyboardInterrupt:
        print("\n\n Interactive input cancelled by user.")
        sys.exit(0)



def main() -> None:

    export_docs = "--docs" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--docs"]


    if args:
        # File path provided as argument
        file_path = args[0]
        try:
            code   = read_from_file(file_path)
            result = analyze_code(code)
            print(result)

            if export_docs:
                export_to_gdoc(result, code)

        except InputTooLargeError as e:
            print(f"Input error: {e}")
        except Exception as e:
            print(f"Error: {e}")

    else:
        code = read_code_from_interactive_input()
        if not code.strip():
            print("\nNo code provided.")
            return

        try:
            result = analyze_code(code)
            print()
            print("-" * 60)
            print(" RESULT OF ANALYSIS")
            print("-" * 60)
            print()
            print(result)
            print()
            print("-" * 60)

            if export_docs:
                export_to_gdoc(result, code)

        except InputTooLargeError as e:
            print(f"\nInput error: {e}")
        except Exception as e:
            print(f"\nError during analysis: {e}")

def export_to_gdoc(analysis: str, code: str) -> None:
    # Attempt to export the analysis to Google Docs
    try:
        from google_docs_export import save_to_google_docs
        save_to_google_docs(analysis,code)
    except ImportError:
        print(
            "\nGoogle Docs export requires extra packages. "
            "Run:  pip install google-api-python-client google-auth-oauthlib"
        )
    except Exception as e:
        print(f"\nGoogle Docs export failed: {e}")


if __name__ == "__main__":
    main()


