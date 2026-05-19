
from typing import Any, List, Callable, Dict
import json
import inspect
from sqlalchemy.ext.asyncio import AsyncSession
from app.ai.llm import LLMClient
from app.ai.types import AgentState
from app.ai.memory import MemoryService

# Params injected at runtime — must NOT appear in LLM tool schema
_INJECTED_PARAMS = {"db", "state", "memory_service", "team_id"}


def _py_to_json_type(ann: Any) -> tuple[str, dict]:
    origin = getattr(ann, "__origin__", None)
    if origin is list:
        inner_args = getattr(ann, "__args__", (str,))
        inner_t, _ = _py_to_json_type(inner_args[0])
        return "array", {"items": {"type": inner_t}}
    if ann is int:
        return "integer", {}
    if ann is float:
        return "number", {}
    if ann is bool:
        return "boolean", {}
    return "string", {}


def _func_to_tool_spec(func: Callable) -> dict:
    """Convert a Python callable to an OpenAI-compatible tool spec dict.

    Keyword-only params (db, state, etc.) are excluded from the schema
    because they are injected at runtime by execute_tool().
    """
    sig = inspect.signature(func)
    doc = inspect.getdoc(func) or func.__name__

    main_desc = doc.split("\n\n")[0].strip()

    # Parse Args: section for per-param descriptions
    arg_docs: dict[str, str] = {}
    in_args = False
    for line in doc.splitlines():
        stripped = line.strip()
        if stripped == "Args:":
            in_args = True
            continue
        if in_args:
            if stripped.startswith(("Returns:", "Raises:", "Note:")):
                break
            if ":" in stripped:
                pname, _, pdesc = stripped.partition(":")
                arg_docs[pname.strip()] = pdesc.strip()

    properties: dict[str, Any] = {}
    required: list[str] = []

    for pname, param in sig.parameters.items():
        if pname in _INJECTED_PARAMS:
            continue
        if param.kind == inspect.Parameter.KEYWORD_ONLY:
            continue

        ann = param.annotation if param.annotation != inspect.Parameter.empty else str
        # Handle Optional[X] / X | None
        origin = getattr(ann, "__origin__", None)
        type_args = getattr(ann, "__args__", ())
        if type(None) in type_args and origin is not None:
            non_none = [a for a in type_args if a is not type(None)]
            ann = non_none[0] if non_none else str

        json_type, extra = _py_to_json_type(ann)
        prop: dict[str, Any] = {"type": json_type, **extra}
        if pname in arg_docs:
            prop["description"] = arg_docs[pname]

        properties[pname] = prop
        if param.default is inspect.Parameter.empty:
            required.append(pname)

    return {
        "type": "function",
        "function": {
            "name": func.__name__,
            "description": main_desc,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
            },
        },
    }


def _tool_call_to_dict(tc: Any) -> dict:
    """Serialize a LiteLLM ChatCompletionMessageToolCall to a plain dict."""
    return {
        "id": tc.id,
        "type": getattr(tc, "type", "function"),
        "function": {
            "name": tc.function.name,
            "arguments": tc.function.arguments,
        },
    }


class BaseAgent:
    name: str = "base"

    def __init__(self, llm: LLMClient, db: AsyncSession, memory_service: MemoryService):
        self.llm = llm
        self.db = db
        self.memory_service = memory_service

    def get_tools(self, state: AgentState) -> List[Callable]:
        return []

    def system_prompt(self, state: AgentState) -> str:
        return "You are a helpful assistant."

    async def execute_tool(self, name: str, args: dict, tools: List[Callable], state: AgentState) -> Any:
        for tool in tools:
            if tool.__name__ == name:
                sig = inspect.signature(tool)
                injected = dict(args)
                params = sig.parameters
                if "state" in params:
                    injected["state"] = state
                if "memory_service" in params:
                    injected["memory_service"] = self.memory_service
                if "db" in params:
                    injected["db"] = self.db
                if "team_id" in params:
                    injected["team_id"] = state.team_id
                if inspect.iscoroutinefunction(tool):
                    return await tool(**injected)
                return tool(**injected)
        return f"Error: Tool {name} not found."

    async def run(self, state: AgentState) -> AgentState:
        tools = self.get_tools(state)
        # Convert Python callables → OpenAI tool specs so the LLM knows about them
        tool_specs = [_func_to_tool_spec(t) for t in tools] if tools else None

        messages: list[dict] = [
            {"role": "system", "content": self.system_prompt(state)}
        ]
        messages.append({"role": "user", "content": state.goal})

        max_loops = 5
        loop = 0
        response = None
        while loop < max_loops:
            loop += 1
            response = await self.llm.chat(
                messages=messages,
                tools=tool_specs,
                team_id=state.team_id,
                user_id=state.user_id,
                run_id=state.run_id,
                agent_name=self.name,
            )

            # Append assistant message as a plain dict for the next LLM call
            if getattr(response, "tool_calls", None):
                messages.append({
                    "role": "assistant",
                    "content": response.content or "",
                    "tool_calls": [_tool_call_to_dict(tc) for tc in response.tool_calls],
                })
                for tool_call in response.tool_calls:
                    func_name = tool_call.function.name
                    call_args = json.loads(tool_call.function.arguments)
                    result = await self.execute_tool(func_name, call_args, tools, state)
                    messages.append({
                        "role": "tool",
                        "content": str(result),
                        "tool_call_id": tool_call.id,
                        "name": func_name,
                    })
            else:
                messages.append({"role": "assistant", "content": response.content or ""})
                break

        state.scratchpad.append({
            "agent": self.name,
            "response": getattr(response, "content", str(response)) if response else "no response",
        })
        state.current_agent = self.name
        return state
