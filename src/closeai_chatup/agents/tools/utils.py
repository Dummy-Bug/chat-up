from e2b.sandbox.commands.command_handle import CommandResult
from e2b_code_interpreter import Execution

MAX_OUTPUT_CHARS: int = 8000
E2B_TOOL_NAMES: list[str] = ["run_code", "write_file", "run_command"]


def clip(text: str) -> str:
    if len(text) <= MAX_OUTPUT_CHARS:
        return text
    dropped: int = len(text) - MAX_OUTPUT_CHARS
    return f"{text[:MAX_OUTPUT_CHARS]}\n...[truncated {dropped} characters]"


def add_section(parts: list[str], label: str, text: str | None) -> None:
    if text is None or text.strip() == "":
        return
    parts.append(f"{label}:\n{text.strip()}")


def format_execution(execution: Execution) -> str:
    parts: list[str] = []
    add_section(parts, "stdout", "".join(execution.logs.stdout))
    add_section(parts, "stderr", "".join(execution.logs.stderr))
    add_section(parts, "result", execution.text)
    if execution.error is not None:
        error: str = f"{execution.error.name}: {execution.error.value}\n{execution.error.traceback}"
        add_section(parts, "error", error)
    if len(parts) == 0:
        return "Code ran with no output."
    return clip("\n".join(parts))


def format_command(result: CommandResult) -> str:
    parts: list[str] = [f"exit_code: {result.exit_code}"]
    add_section(parts, "stdout", result.stdout)
    add_section(parts, "stderr", result.stderr)
    add_section(parts, "error", result.error)
    return clip("\n".join(parts))
