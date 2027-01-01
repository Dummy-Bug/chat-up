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