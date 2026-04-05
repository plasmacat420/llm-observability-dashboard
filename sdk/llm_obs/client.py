import time
from functools import wraps

import httpx


class ObservabilityClient:
    """
    Drop-in wrapper for OpenAI/Anthropic clients.

    Usage:
        from llm_obs import ObservabilityClient
        obs = ObservabilityClient(api_url="http://localhost:8000", app_name="my-app")

        @obs.trace(tags=["production"])
        async def call_llm(prompt):
            return await openai_client.chat.completions.create(...)

        # Or manually:
        result = await obs.track(
            model="gpt-4o",
            prompt="Hello",
            fn=lambda: openai_client.chat.completions.create(...)
        )
    """

    def __init__(self, api_url: str, app_name: str = "default"):
        self.api_url = api_url.rstrip("/")
        self.app_name = app_name
        self.client = httpx.AsyncClient(timeout=5.0)

    def trace(self, tags: list[str] | None = None, metadata: dict | None = None):
        """Decorator that auto-logs any async function returning an OpenAI completion."""
        tags = tags or []
        metadata = metadata or {}

        def decorator(fn):
            @wraps(fn)
            async def wrapper(*args, **kwargs):
                start = time.time()
                try:
                    result = await fn(*args, **kwargs)
                    latency_ms = int((time.time() - start) * 1000)
                    await self._log_success(result, latency_ms, tags, metadata)
                    return result
                except Exception as e:
                    latency_ms = int((time.time() - start) * 1000)
                    await self._log_error(str(e), latency_ms, tags, metadata)
                    raise

            return wrapper

        return decorator

    async def _log_success(self, completion, latency_ms: int, tags: list, metadata: dict):
        """Extract fields from OpenAI completion and POST to /api/logs. Silently fails."""
        try:
            entry = {
                "model": getattr(completion, "model", "unknown"),
                "provider": self._infer_provider(getattr(completion, "model", "")),
                "prompt": "",
                "response": "",
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0,
                "latency_ms": latency_ms,
                "status": "success",
                "app_name": self.app_name,
                "tags": tags,
                "metadata": metadata,
            }

            # Extract usage
            if hasattr(completion, "usage") and completion.usage:
                entry["prompt_tokens"] = getattr(completion.usage, "prompt_tokens", 0) or 0
                entry["completion_tokens"] = getattr(completion.usage, "completion_tokens", 0) or 0
                entry["total_tokens"] = getattr(completion.usage, "total_tokens", 0) or 0

            # Extract response text
            if hasattr(completion, "choices") and completion.choices:
                choice = completion.choices[0]
                if hasattr(choice, "message") and choice.message:
                    entry["response"] = getattr(choice.message, "content", "") or ""
                elif hasattr(choice, "text"):
                    entry["response"] = choice.text or ""

            await self.log(entry)
        except Exception:
            pass  # Never let observability break the app

    async def _log_error(self, error_msg: str, latency_ms: int, tags: list, metadata: dict):
        """Log a failed LLM call. Silently fails."""
        try:
            entry = {
                "model": "unknown",
                "provider": "unknown",
                "prompt": "",
                "response": "",
                "latency_ms": latency_ms,
                "status": "error",
                "error_message": error_msg,
                "app_name": self.app_name,
                "tags": tags,
                "metadata": metadata,
            }
            await self.log(entry)
        except Exception:
            pass

    async def log(self, entry: dict) -> bool:
        """Manually log any entry dict. Returns True on success."""
        try:
            await self.client.post(f"{self.api_url}/api/logs", json=entry)
            return True
        except Exception:
            return False

    def _infer_provider(self, model: str) -> str:
        model_lower = model.lower()
        if "claude" in model_lower:
            return "anthropic"
        if "llama" in model_lower or "groq" in model_lower:
            return "groq"
        return "openai"

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        await self.client.aclose()
