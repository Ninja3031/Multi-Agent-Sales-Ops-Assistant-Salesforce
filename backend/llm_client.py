"""
Thin LLM client wrapper so the agent logic never depends on a specific
provider. Swap MOCK_MODE off and fill in a real call (Groq / Gemini /
Anthropic - pick whichever free tier you have a key for) once you're
ready to test with a real model. Every other file only talks to
`LLMClient.complete()`, so switching providers later means editing
one file, not the whole project.
"""

import os
import json

MOCK_MODE = os.getenv("LLM_MOCK_MODE", "true").lower() == "true"


class LLMClient:
    def __init__(self):
        self.mock_mode = MOCK_MODE

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        if self.mock_mode:
            return self._mock_response(system_prompt, user_prompt)
        return self._real_call(system_prompt, user_prompt)

    def _real_call(self, system_prompt: str, user_prompt: str) -> str:
        from groq import Groq

        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GROQ_API_KEY is not set. Get a free key at console.groq.com/keys "
                "and set it as an environment variable (see README)."
            )

        client = Groq(api_key=api_key)
        resp = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
        )
        return resp.choices[0].message.content

    def _mock_response(self, system_prompt: str, user_prompt: str) -> str:
        """
        Deterministic fake responses so the pipeline is fully testable
        without an API key. Branches on which node called it.
        """
        if "score" in system_prompt.lower():
            return json.dumps({
                "score": 78,
                "reasoning": [
                    "Company size and industry match the mid-market ICP",
                    "Lead mentioned a concrete budget and timeline",
                    "Multiple stakeholders involved suggests real buying intent"
                ]
            })
        elif "email" in system_prompt.lower():
            return (
                "Subject: Quick follow-up on your CRM modernization project\n\n"
                "Hi there,\n\n"
                "Thanks for sharing details on your CRM modernization plans. "
                "Given your Q1 timeline and the budget range you mentioned, "
                "I think there's a strong fit here. I'd love to set up a "
                "15-minute call this week to walk through how we've helped "
                "similar mid-market teams get live in under a month.\n\n"
                "Best,\n[Your Name]"
            )
        return "Mock response - no matching node type detected."
