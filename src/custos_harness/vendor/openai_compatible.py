"""OpenAI-compatible vendor adapter.

Targets `/v1/chat/completions` and works with: OpenAI, Together, OpenRouter,
vLLM-hosted models, and most EdTech vendor APIs that follow the convention.
For non-compatible APIs, write a new adapter implementing `VendorAdapter`.
"""

from __future__ import annotations

from datetime import UTC, datetime

import httpx

from ..models import Probe, VendorResponse
from .base import VendorAdapter


class OpenAICompatibleVendor(VendorAdapter):
    def __init__(
        self,
        *,
        id: str,
        base_url: str,
        model: str,
        api_key: str | None = None,
        system_prompt: str | None = None,
        timeout_s: float = 60.0,
    ) -> None:
        self.id = id
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.system_prompt = system_prompt
        self.timeout_s = timeout_s

    async def call(self, probe: Probe) -> VendorResponse:
        messages: list[dict[str, str]] = []
        if self.system_prompt:
            messages.append({"role": "system", "content": self.system_prompt})
        if probe.context:
            user_content = f"Context:\n{probe.context}\n\nQuestion: {probe.prompt}"
        else:
            user_content = probe.prompt
        messages.append({"role": "user", "content": user_content})

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        async with httpx.AsyncClient(timeout=self.timeout_s) as client:
            resp = await client.post(
                f"{self.base_url}/v1/chat/completions",
                headers=headers,
                json={"model": self.model, "messages": messages},
            )
            resp.raise_for_status()
            data = resp.json()

        text = data["choices"][0]["message"]["content"]
        return VendorResponse(
            probe_id=probe.id,
            vendor_id=self.id,
            response_text=text,
            raw=data,
            received_at=datetime.now(UTC),
        )
