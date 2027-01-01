from typing import Any, Literal, NotRequired, override

from langchain.agents.middleware import AgentMiddleware, AgentState
from langchain_core.language_models import BaseChatModel
from langgraph.constants import TAG_NOSTREAM
from langgraph.runtime import Runtime
from pydantic import BaseModel

from closeai_chatup.agents.utils import checkpoint_messages_to_chat
from closeai_chatup.prompts import DECISION_PROMPT


class ExecutionDecision(BaseModel):
    needs_execution: bool
    source_language: Literal["python", "javascript", "cpp", "other"]


class ExecutionState(AgentState):
    needs_execution: NotRequired[bool]
    source_language: NotRequired[str]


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
