from typing import Literal

from e2b import SandboxNotRunningException, NotFoundException, TimeoutException
from e2b.sandbox.commands.command_handle import CommandResult, CommandExitException

from e2b_code_interpreter import Sandbox, Execution
from langchain_core.tools import tool, BaseTool
from langgraph.prebuilt import ToolRuntime

from closeai_chatup.agents.tools.utils import format_execution, format_command
from closeai_chatup.configs import Settings


def get_thread_id(runtime: ToolRuntime) -> str:
    thread_id: str = runtime.config["configurable"]["thread_id"]
    return thread_id


def open_sandbox(settings: Settings, sandbox_ids: dict[str, str], thread_id: str) -> Sandbox:
    api_key: str = settings.e2b_api_key.get_secret_value()
    timeout: int = settings.e2b_sandbox_timeout_seconds
    sandbox_id: str | None = sandbox_ids.get(thread_id)

    if sandbox_id is not None:
        try:
            return Sandbox.connect(sandbox_id, timeout=timeout, api_key=api_key)
        except (NotFoundException, SandboxNotRunningException):
            pass

    sandbox: Sandbox = Sandbox.create(
        timeout=timeout,
        metadata={"thread_id": thread_id},
        api_key=api_key,
    )
    sandbox_ids[thread_id] = sandbox.sandbox_id
    return sandbox


def kill_sandboxes(settings: Settings, sandbox_ids: dict[str, str]) -> None:
    api_key: str = settings.e2b_api_key.get_secret_value()
    for sandbox_id in sandbox_ids.values():
        try:
            Sandbox.kill(sandbox_id, api_key=api_key)
        except Exception:
            continue
    sandbox_ids.clear()


def build_e2b_tools(settings: Settings, sandbox_ids: dict[str, str]) -> list[BaseTool]:
    timeout: int = settings.e2b_execution_timeout_seconds

    @tool(description="Run Python or JavaScript code in this thread's sandbox. Variables stay in the sandbox for later calls in this thread.")
    def run_code(
            code: str,
            runtime: ToolRuntime,
            language: Literal["python", "javascript"] = "python",
    ) -> str:
        sandbox: Sandbox = open_sandbox(settings, sandbox_ids, get_thread_id(runtime))
        try:
            execution: Execution = sandbox.run_code(code, language=language, timeout=timeout)
        except TimeoutException:
            return f"Code execution timed out after {timeout} seconds."
        return format_execution(execution)

    @tool(description="Write a text file in this thread's sandbox, replacing any file at the same path.")
    def write_file(path: str, content: str, runtime: ToolRuntime) -> str:
        sandbox: Sandbox = open_sandbox(settings, sandbox_ids, get_thread_id(runtime))
        sandbox.files.write(path, content)
        return f"Wrote {path} ({len(content)} characters)."

    @tool(description="Run a shell command in this thread's sandbox, such as compiling or running a file. Files stay in the sandbox for later calls in this thread.")
    def run_command(command: str, runtime: ToolRuntime) -> str:
        sandbox: Sandbox = open_sandbox(settings, sandbox_ids, get_thread_id(runtime))
        try:
            result: CommandResult = sandbox.commands.run(command, timeout=timeout)
        except CommandExitException as failed:
            return format_command(failed)
        except TimeoutException:
            return f"Command timed out after {timeout} seconds."
        return format_command(result)

    return [run_code, write_file, run_command]
