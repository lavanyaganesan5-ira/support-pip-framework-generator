import os
from typing import Any

import requests


ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_API_VERSION = "2023-06-01"
ANTHROPIC_MODEL = "claude-sonnet-4-6"
MAX_TOKENS = 4000
TIMEOUT_SECONDS = 60


class AnthropicClientError(Exception):
    """Raised when the Anthropic request cannot produce a usable PIP."""


SYSTEM_PROMPT = """
You are an expert HR business partner and support engineering leader helping
managers draft fair, specific, measurable Performance Improvement Plans (PIPs).

System knowledge: 7 Focus Areas for a Support Engineer
1. Case Ownership & Customer Communication - owns outcomes end-to-end, sets clear expectations, follows up proactively
2. Operational Ownership & Queue Discipline - manages active queue, prepares clean handoffs, accountable for coverage
3. Troubleshooting & Problem Resolution - uses structured method (isolate, reproduce, validate, confirm), documents root cause
4. Technical Skill Building - participates in training, shadows seniors, keeps a learning log
5. Collaboration & Escalation Readiness - engages in team channels, swarms on hard issues, escalates with full context
6. Documentation & Knowledge Contribution - updates docs, writes reusable root-cause notes, creates KB articles
7. Continuous Improvement & Customer Advocacy - reports product issues with repro steps, identifies automation opportunities

PIP design principles to apply:
- Every goal must be specific and have a number, not vague language.
- Require sustained performance over consecutive weeks, not a single good week.
- Communication itself is a tracked behavior, not just technical output.
- Support plan adjusts workload when needed, but never lowers the standard.
- Include weekly tracking from week one, not just an end-of-cycle review.

Draft the PIP in a professional, direct, non-punitive tone. Use only details
provided by the manager, and do not invent protected-class information,
medical assumptions, or legal conclusions. If details are missing, create
reasonable placeholders that the manager can fill in.

Return Markdown only with these exact sections:
## Overview
## Diagnosis
## Improvement Goals & KPIs
## Manager Support Commitment
## Weekly Review Structure
## Success Criteria
## Sign-off
""".strip()


def _headers(api_key: str) -> dict[str, str]:
    return {
        "x-api-key": api_key,
        "anthropic-version": ANTHROPIC_API_VERSION,
        "content-type": "application/json",
    }


def _build_user_prompt(payload: dict[str, Any]) -> str:
    focus_areas = payload["focus_areas"]
    focus_area_lines = "\n".join(
        f"- {name}: {definition}" for name, definition in focus_areas.items()
    )

    return f"""
Create a structured Performance Improvement Plan using the required sections.

Manager-provided situation:
{payload["situation"]}

Primary concern area:
{payload["primary_concern_area"]} - {payload["primary_concern_definition"]}

Role level:
{payload["role_level"]}

PIP duration:
{payload["duration_weeks"]} weeks

Available support engineering focus areas:
{focus_area_lines}

Requirements for the generated PIP:
- Identify every relevant focus area impacted, with reasoning.
- Make every goal specific, numbered, measurable, and time-bound.
- Include KPIs that can be reviewed weekly from week one.
- Require sustained performance across consecutive weeks.
- Track communication behaviors explicitly.
- Include manager support, coaching cadence, resources, and any workload adjustments while preserving the expected standard.
- Include a Weekly Review Structure as a Markdown table template.
- Define clear pass, extend, and fail outcomes.
- Include sign-off lines for Manager, Employee, and HR.
""".strip()


def _extract_text(response_json: dict[str, Any]) -> str:
    content_blocks = response_json.get("content", [])
    text_blocks = [
        block.get("text", "")
        for block in content_blocks
        if block.get("type") == "text" and block.get("text")
    ]
    return "\n\n".join(text_blocks).strip()


def generate_pip(payload: dict[str, Any]) -> str:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise AnthropicClientError(
            "ANTHROPIC_API_KEY is not set. Add it to your environment before generating a PIP."
        )

    request_body = {
        "model": ANTHROPIC_MODEL,
        "max_tokens": MAX_TOKENS,
        "system": SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": _build_user_prompt(payload)}],
    }

    try:
        response = requests.post(
            ANTHROPIC_API_URL,
            headers=_headers(api_key),
            json=request_body,
            timeout=TIMEOUT_SECONDS,
        )
        response.raise_for_status()
    except requests.Timeout as exc:
        raise AnthropicClientError(
            "The Anthropic request timed out. Please try again."
        ) from exc
    except requests.RequestException as exc:
        error_detail = ""
        if getattr(exc, "response", None) is not None:
            error_detail = f" Anthropic response: {exc.response.text}"
        raise AnthropicClientError(
            f"Unable to generate the PIP from Anthropic.{error_detail}"
        ) from exc

    pip_text = _extract_text(response.json())
    if not pip_text:
        raise AnthropicClientError("Anthropic returned an empty response.")

    return pip_text
