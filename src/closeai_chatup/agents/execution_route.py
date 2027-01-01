from typing import Any, Callable, Literal, NotRequired, cast, override

from langchain.agents.middleware import AgentMiddleware, AgentState, ModelRequest, ModelResponse
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import SystemMessage
from langchain_core.tools import BaseTool
from langgraph.constants import TAG_NOSTREAM
from langgraph.runtime import Runtime
from pydantic import BaseModel

from closeai_chatup.agents.tools.utils import E2B_TOOL_NAMES
from closeai_chatup.agents.utils import checkpoint_messages_to_chat
from closeai_chatup.prompts import DECISION_PROMPT, EXECUTE_NOTE_END, EXECUTE_NOTE_START, LANGUAGE_NOTES


class ExecutionDecision(BaseModel):
    needs_execution: bool
    source_language: Literal["python", "javascript", "cpp", "other"]


class ExecutionState(AgentState):
    needs_execution: NotRequired[bool]
    source_language: NotRequired[str]


def build_execute_note(source_language: str) -> str:
    return f"{EXECUTE_NOTE_START}\n{LANGUAGE_NOTES[source_language]}\n{EXECUTE_NOTE_END}"


def remove_e2b_tools(tools: list[BaseTool | dict[str, Any]]) -> list[BaseTool | dict[str, Any]]:
    kept: list[BaseTool | dict[str, Any]] = []
    for tool in tools:
        if isinstance(tool, BaseTool) and tool.name in E2B_TOOL_NAMES:
            continue
        kept.append(tool)
    return kept


class ExecutionRouteMiddleware(AgentMiddleware):
    state_schema = ExecutionState

    def __init__(self, model: BaseChatModel) -> None:
        super().__init__()
        self.model = model

    @override
    def before_agent(self, state: AgentState, runtime: Runtime) -> dict[str, Any]:
        decision_input: list[dict[str, str]] = [{"role": "system", "content": DECISION_PROMPT}]
        decision_input.extend(checkpoint_messages_to_chat(state["messages"]))

        decider = self.model.with_structured_output(ExecutionDecision)
        decision = decider.invoke(decision_input, config={"tags": [TAG_NOSTREAM]})
        if not isinstance(decision, ExecutionDecision):
            raise ValueError("The decision model returned no decision")

        return {
            "needs_execution": decision.needs_execution,
            "source_language": decision.source_language,
        }

    @override
    def wrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        state: ExecutionState = cast(ExecutionState, request.state)
        if state.get("needs_execution"):
            note: str = build_execute_note(state["source_language"])
            system_message: SystemMessage = SystemMessage(content=f"{request.system_prompt}\n\n{note}")
            return handler(request.override(system_message=system_message))
        return handler(request.override(tools=remove_e2b_tools(request.tools)))
