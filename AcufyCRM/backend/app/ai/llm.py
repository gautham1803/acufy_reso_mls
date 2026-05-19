import datetime
from dataclasses import dataclass
from uuid import UUID
from typing import Any, TYPE_CHECKING
import litellm
from litellm import acompletion, aembedding
from litellm.utils import completion_cost
from langfuse import Langfuse
from langfuse.decorators import langfuse_context

from app.core.config import Settings
from app.core.redis import get_redis_pool
from app.ai.types import Message, LLMResponse

class BudgetExceededError(Exception):
    """Raised when team or user daily budget is exceeded."""
    pass

@dataclass
class LLMClient:
    settings: Settings
    langfuse: Langfuse

    async def _check_budget(self, redis: Any, team_id: UUID, user_id: UUID) -> tuple[str, str]:
        date_str = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d")
        team_key = f"budget:team:{team_id}:{date_str}"
        user_key = f"budget:user:{user_id}:{date_str}"

        # Initialize to 0 if not exists, return float
        team_spent = float(await redis.get(team_key) or 0.0)
        user_spent = float(await redis.get(user_key) or 0.0)

        if team_spent >= self.settings.llm_budget_per_team_daily_usd:
            raise BudgetExceededError(f"Team daily budget exceeded ({team_spent} >= {self.settings.llm_budget_per_team_daily_usd})")
        if user_spent >= self.settings.llm_budget_per_user_daily_usd:
            raise BudgetExceededError(f"User daily budget exceeded ({user_spent} >= {self.settings.llm_budget_per_user_daily_usd})")
        
        return team_key, user_key

    async def _update_budget(self, redis: Any, team_key: str, user_key: str, cost: float) -> None:
        if cost <= 0:
            return
        await redis.incrbyfloat(team_key, cost)
        await redis.incrbyfloat(user_key, cost)
        # expire keys after 48h
        await redis.expire(team_key, 172800)
        await redis.expire(user_key, 172800)

    async def chat(
        self,
        messages: list[Message],
        *,
        model: str | None = None,
        tools: list[Any] | None = None,
        team_id: UUID,
        user_id: UUID,
        run_id: UUID,
        agent_name: str,
        temperature: float | None = None,
    ) -> LLMResponse:
        redis = get_redis_pool()
        team_key, user_key = await self._check_budget(redis, team_id, user_id)

        actual_model = model or self.settings.llm_default_model

        kwargs: dict[str, Any] = {
            "messages": messages,
            "temperature": temperature if temperature is not None else self.settings.llm_temperature,
            "max_tokens": self.settings.llm_max_tokens_per_request,
            "metadata": {
                "team_id": str(team_id),
                "user_id": str(user_id),
                "run_id": str(run_id),
                "agent_name": agent_name
            }
        }
        if tools:
            kwargs["tools"] = tools

        # Langfuse tracing (optional — may be None if not configured)
        try:
            trace = self.langfuse.trace(
                name=agent_name,
                session_id=str(run_id),
                user_id=str(user_id),
                metadata=kwargs["metadata"],
            ) if self.langfuse else None
        except Exception:
            trace = None

        try:
            try:
                response = await acompletion(model=actual_model, **kwargs)
            except litellm.RateLimitError:
                # Groq quota exhausted — fall back to OpenAI
                response = await acompletion(model=self.settings.llm_fallback_model, **kwargs)

            try:
                cost = completion_cost(completion_response=response)
            except Exception:
                cost = 0.0

            if trace:
                try:
                    trace.generation(
                        name="chat_completion",
                        model=response.model,
                        model_parameters={"temperature": kwargs["temperature"]},
                        input=messages,
                        output=response.choices[0].message.model_dump(),
                        usage={
                            "prompt_tokens": response.usage.prompt_tokens,
                            "completion_tokens": response.usage.completion_tokens,
                            "total_tokens": response.usage.total_tokens,
                            "cost": cost
                        },
                    )
                except Exception:
                    pass

            if cost > 0:
                await self._update_budget(redis, team_key, user_key, cost)

            msg = response.choices[0].message
            return LLMResponse(
                content=msg.content,
                role=msg.role,
                tool_calls=msg.tool_calls,
                cost=cost
            )
        except Exception as e:
            if trace:
                try:
                    trace.update(level="ERROR", status_message=str(e))
                except Exception:
                    pass
            raise

    async def embed(self, text: str, *, team_id: UUID) -> list[float]:
        # Groq doesn't provide embeddings, so we route to OpenAI or Cohere using litellm
        model = self.settings.llm_embedding_model # e.g. text-embedding-3-small
        try:
            res = await aembedding(
                model=model,
                input=text,
            )
            cost = completion_cost(completion_response=res) or 0.0
            
            # Optionally track embedding budget separately via Redis
            redis = get_redis_pool()
            date_str = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d")
            team_key = f"budget:embed:team:{team_id}:{date_str}"
            if cost > 0:
                await redis.incrbyfloat(team_key, cost)
                await redis.expire(team_key, 172800)

            # litellm returns a list of embeddings
            return res.data[0]["embedding"]
        except Exception as e:
            # litellm can handle fallback or just raise
            raise
