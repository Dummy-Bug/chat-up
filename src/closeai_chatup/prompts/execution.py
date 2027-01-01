DECISION_PROMPT: str = """Decide how the latest user message in this conversation should be answered.

needs_execution is true when the message should be answered by writing and running code:
- a deterministic result that code can produce or check, such as program output, a calculation, parsing, data processing or running a program
- a follow-up that depends on code already run in this conversation
- predicting what a snippet prints or returns, even if the result could be guessed
needs_execution is false only for conversation, opinion, or a question that memory already covers and that does not need a computed result.

source_language is the language the code in the latest user message is written in:
- label the snippet as given; do not translate it and do not relabel it as Python
- C++ (iostream, cout, cin, #include, int main) is cpp, JavaScript is javascript, Python is python
- a calculation with no source snippet that still needs code is python
- another language, or no code to run, is other"""

EXECUTE_NOTE_START: str = "This turn was routed to sandbox execution. Compute the result with the sandbox tools and base the reply on their output."

LANGUAGE_NOTES: dict[str, str] = {
    "python": "The source language is Python. Run that code with run_code and language python. Do not translate it.",
    "javascript": "The source language is JavaScript. Run that code with run_code and language javascript. Do not translate it into Python.",
    "cpp": (
        "The source language is C++. Write the user's snippet unchanged to a .cpp file with write_file, "
        "then compile it with g++ and run the binary with run_command. "
        "If g++ is missing, install it, then compile. Do not rewrite the snippet as Python or JavaScript."
    ),
    "other": "Run the user's code in the language it is written in, using write_file and run_command. Do not rewrite it as Python.",
}

EXECUTE_NOTE_END: str = """If a run fails, read the error and run a fixed version in the same language in the same sandbox.
The reply must include the value that came back from the tool.
Memory language preferences still control code samples shown to the user. Execution must use the source language above."""
