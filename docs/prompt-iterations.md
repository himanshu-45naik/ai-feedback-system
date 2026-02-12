# Prompt iterations

History of prompts tried for `analyze_review` before the current one in
`backend/app/services/llm.py`, and why each was replaced.

## Iteration 1

This did not only provided Json output but also provided markdowns, explainations.
therefore an extract_json was required to extract info in case of unnecessary info is also given.

```text
prompt = f"""
You are an AI assistant.

User rating: {rating}
User review: {review}

Return ONLY valid JSON with this exact schema:
{{
  "user_response": string,
  "summary": string,
  "actions": string
}}
"""
```

## Iteration 2

This prompt did not consistently provide the output as per the requirement,
at times the numbered points where not right, inner json structure was given

```text
prompt = f"""
You are a backend API.

Respond ONLY with valid JSON.
Do NOT include markdown.
Do NOT include explanations.
Do NOT include extra text.

Schema:
{{
"user_response": string,
"conclusion": string,
"summary": string,
"actions": string
}}

User rating: {rating}
User review: {review}

The schema's attribute must strictly follow these rules:
- user_response : must have appropriate, polite reponse to the user based on the User review. Remember if the experience was bad, then let the user know that we will get back to you
- conclusion : based on the User review, strictly categorize into Positive feedback or Negative Feedback or Constructive Feedback.
- summary : must summarize the user review. Give bulleted points.
- actions : Recommend appropriate and important actions that should be taken by the admin. Give numbered points.
"""
```

## Current

See `analyze_review()` in `backend/app/services/llm.py`: explicit JSON shape with
per-field rules, plus `extract_json()` / `normalize_response()` as a safety net.
