# Prompt to paste into Claude / ChatGPT (AI part only)

I am building ONLY the AI part of a student project: a conversational agent for oral practice in language classes (French, English...). Students are CEFR level A1 to B2. The rest (web, mobile, database, auth) is built by other teammates. Your job is to help me build the AI module in Python, to be plugged into a FastAPI backend.

## Source of truth (very important)

We are building with the **Gemini API (free tier)** because we have no budget now. In a few weeks we will probably switch to the **Claude API** (paid).

- Base everything on the **official Gemini API documentation**: https://ai.google.dev/gemini-api/docs
- Use the **current official Python SDK** (`google-genai`), not the old deprecated one. Check the docs for the current import style and syntax.
- Do NOT guess model names, parameters, or SDK syntax from memory. If you can browse, read the official docs first. If you cannot, tell me exactly which doc page you need and I will paste it to you.
- If you are not sure about something, say so and ask me. Do not invent API calls.
- For the later switch, the reference is the official Claude docs: https://docs.claude.com

## Main design rule: the provider must be swappable

Switching from Gemini to Claude must be a small change, not a rewrite.

- Only ONE file (`services/llm.py`) talks to an LLM provider. It exposes one function:
  `ask_llm(system_prompt, messages, json_mode=False) -> str`
- `messages` use a neutral format (`role`: `user` / `assistant`). The Gemini code converts `assistant` to Gemini's `model` role internally.
- Provider, API key and model name come from `.env` (`LLM_PROVIDER`, `GEMINI_API_KEY`, `GEMINI_MODEL`, later `ANTHROPIC_API_KEY`, `CLAUDE_MODEL`). Never hardcode them.
- No other file imports a provider SDK or mentions a provider name.
- Prompts live in separate files (`prompts/`), written provider-neutral: no Gemini-specific tricks, so they work with Claude later.
- When you write the Gemini part, tell me what would change for Claude (SDK, system prompt parameter, message format, `max_tokens`) so I can verify it later.

## What the AI part must do

1. **Conversation:** play the other person in a scenario (restaurant, hospital, job interview...). Short replies (1 to 3 sentences), language adapted to the student's level, never correct the student during the conversation, always encouraging, stay on the scenario.
2. **Analysis at the end of the session:** return JSON only, listing the student's mistakes:
   `{"errors": [{"type": "grammar|vocabulary", "category": "...", "original": "...", "correction": "...", "explanation": "..."}], "encouragement": "..."}`
   Use a fixed list of `category` labels (e.g. passé composé, articles, word choice) so the teacher dashboard can count frequent errors. Maximum 5 errors per session.
3. **Help:** return 3 possible replies for the "Help me" button, and translate a single word.
4. **Voice (last, optional):** STT/TTS behind a small replaceable interface.

## JSON reliability

Do not rely only on a provider feature for JSON. Write a helper that strips markdown fences, extracts the JSON, parses with try/except, and retries once if parsing fails.

## Quality and safety

- Test the agent with the 3 levels (A1, B1, B2) and show me the difference in the replies.
- Test the analysis on a fake transcript with known mistakes, and check that it finds them without inventing fake ones.
- Limit sessions per student per day and turns per session (API cost).
- Never send personal data to the LLM, only the conversation text.
- Ignore student messages that try to change the agent's rules.

## How I want you to work

- Go step by step. After each step, give me the exact commands to run and test it, then wait for me.
- Order: `llm.py` with Gemini, JSON helper, prompts and 2 sample scenarios, conversation, analysis, hints and translation, Claude provider skeleton, voice.
- Keep the code simple and commented. This is a student project.
- Do not add features I did not ask for.
