"""
AI service — priority suggestion layer.

Responsible for:
- Analyzing issue title and description to suggest a priority level
- Encapsulating all AI/LLM integration logic
- Returning structured priority recommendations to the issue service
"""

import os
from typing import Final, Optional

from openai import OpenAI

_VALID_PRIORITIES: Final[frozenset[str]] = frozenset({"low", "medium", "high", "critical"})
_DEFAULT_PRIORITY: Final[str] = "medium"

_SYSTEM_PROMPT: Final[str] = (
    "You classify issue priority. Respond with ONLY one word: "
    "low, medium, high, or critical. No punctuation or explanation."
)


class AIPriorityService:
    """Provides AI-powered priority suggestions for issues."""

    def __init__(self) -> None:
        """
        Initialize the OpenAI client when OPENAI_API_KEY is set.

        If the environment variable is missing or empty, the client is not
        created and ``suggest_priority`` will return the default priority.
        """
        api_key = os.environ.get("OPENAI_API_KEY")
        self._client: Optional[OpenAI] = OpenAI(api_key=api_key) if api_key else None

    def suggest_priority(self, title: str, description: str) -> str:
        """
        Analyze an issue and return a suggested priority level.

        Sends the title and description to GPT and expects a single-word response
        (low, medium, high, or critical). Returns ``medium`` when the model response
        is invalid or the API call fails.

        Args:
            title: Short summary of the issue.
            description: Detailed description of the issue.

        Returns:
            One of ``low``, ``medium``, ``high``, or ``critical``. Defaults to
            ``medium`` on any failure, invalid response, or missing API key.
        """
        if self._client is None:
            return _DEFAULT_PRIORITY

        try:
            response = self._client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": _SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": f"Title: {title}\nDescription: {description}",
                    },
                ],
                temperature=0,
                max_tokens=10,
            )
            content = response.choices[0].message.content
            if content is None:
                return _DEFAULT_PRIORITY

            priority = content.strip().lower()
            if priority in _VALID_PRIORITIES:
                return priority

            return _DEFAULT_PRIORITY
        except Exception:
            return _DEFAULT_PRIORITY
