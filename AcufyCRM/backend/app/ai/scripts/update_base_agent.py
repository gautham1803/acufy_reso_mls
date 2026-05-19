import os
import ast

base_py = """
from typing import Any, List, Callable, Dict
import json
import inspect
from sqlalchemy.ext.asyncio import AsyncSession
from app.ai.llm import LLMClient
from app.ai.types import AgentState, Message
from app.ai.memory import MemoryService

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

    async def execute_tool(self, name: str, args: dict, tools: List[Callable]) -> Any:
        for tool in tools:
            if tool.__name__ == name:
                if inspect.iscoroutinefunction(tool):
                    return await tool(**args)
                return tool(**args)
        return f"Error: Tool {name} not found."

    async def run(self, state: AgentState) -> AgentState:
        tools = self.get_tools(state)
        # We need to construct the chat, append tool calls and responses in a loop
        messages = [Message(role="system", content=self.system_prompt(state))]
        if state.history:
             for m in state.history:
                 messages.append(m)
        else:
             messages.append(Message(role="user", content=state.goal))

        max_loops = 5
        loop = 0
        while loop < max_loops:
            loop += 1
            response = await self.llm.chat(
                messages=messages,
                tools=tools if tools else None,
                team_id=state.team_id,
                user_id=state.user_id,
                run_id=state.run_id,
                agent_name=self.name
            )
            messages.append(response)
            
            if response.tool_calls:
                for tool_call in response.tool_calls:
                    func_name = tool_call.function.name
                    args = json.loads(tool_call.function.arguments)
                    result = await self.execute_tool(func_name, args, tools)
                    messages.append(Message(
                        role="tool",
                        content=str(result),
                        tool_call_id=tool_call.id,
                        name=func_name
                    ))
            else:
                break
        
        state.scratchpad.append({"agent": self.name, "response": response.content})
        state.current_agent = self.name
        return state
"""
with open("backend/app/ai/agents/base.py", "w") as f:
    f.write(base_py)
print("Updated base.py to support generic tool loops")
