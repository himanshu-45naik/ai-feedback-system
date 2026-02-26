import json
import re
from functools import lru_cache

from groq import Groq

from ..config import GROQ_API_KEY, GROQ_MODEL


@lru_cache(maxsize=1)
def get_client() -> Groq:
    """Create the Groq client on first use, so the API can start without a key."""
    return Groq(api_key=GROQ_API_KEY)

def extract_json(text: str):
    """Extract JSON from LLM response, handling markdown and extra text"""
    try:
        # Remove markdown code blocks
        text = text.strip()
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        
        # Find JSON object
        match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', text, re.DOTALL)
        
        if not match:
            raise ValueError("No JSON found in response")
        
        json_str = match.group().strip()
        return json.loads(json_str)
        
    except Exception as e:
        raise ValueError(f"Failed to extract JSON: {str(e)}")

def normalize_response(result: dict) -> dict:
    """Convert list fields to formatted strings
        - summary and actions: are given as list of bulleted points and numbered points respectively
        - conclusion: incase output is given as more positive, less positive,netc
        """
    
    # Handle summary - convert list to bullet points
    if isinstance(result.get('summary'), list):
        summary_lines = [line.strip().lstrip('•-*').strip() for line in result['summary'] if line.strip()]
        result['summary'] = '\n'.join([f"• {line}" for line in summary_lines])
    elif isinstance(result.get('summary'), str):
        if not result['summary'].strip().startswith('•'):
            lines = [line.strip() for line in result['summary'].split('\n') if line.strip()]
            result['summary'] = '\n'.join([f"• {line.lstrip('•-*').strip()}" for line in lines])
    
    # Handle actions - convert list to numbered points
    if isinstance(result.get('actions'), list):
        action_lines = [line.strip().lstrip('0123456789.-').strip() for line in result['actions'] if line.strip()]
        result['actions'] = '\n'.join([f"{i+1}. {line}" for i, line in enumerate(action_lines)])
    elif isinstance(result.get('actions'), str):
        if not result['actions'].strip()[0].isdigit():
            lines = [line.strip() for line in result['actions'].split('\n') if line.strip()]
            result['actions'] = '\n'.join([f"{i+1}. {line.lstrip('0123456789.-').strip()}" 
                                          for i, line in enumerate(lines)])
    
    # Normalize conclusion
    valid_conclusions = ["Positive Feedback", "Negative Feedback", "Constructive Feedback"]
    if result.get('conclusion') not in valid_conclusions:
        conclusion_lower = result['conclusion'].lower()
        if "positive" in conclusion_lower:
            result['conclusion'] = "Positive Feedback"
        elif "negative" in conclusion_lower:
            result['conclusion'] = "Negative Feedback"
        else:
            result['conclusion'] = "Constructive Feedback"
    
    return result

def analyze_review(rating: int, review: str):

    prompt = f"""You are a customer feedback analysis API. Return ONLY a JSON object, nothing else.

    User Rating: {rating}/5
    User Review: {review}

    Return this EXACT JSON structure:
    {{
    "user_response": "<polite response to the user based on their feedback>",
    "conclusion": "<must be EXACTLY one of: 'Positive Feedback' OR 'Negative Feedback' OR 'Constructive Feedback'>",
    "summary": "<bullet points summarizing key points from the review>",
    "actions": "<numbered action items for the admin team>"
    }}

    RULES:
    1. user_response: Write a polite, empathetic response to the customer. If negative, acknowledge concerns and mention follow-up. If positive, thank them warmly. If neutral, thank them and note their feedback.

    2. conclusion: Choose EXACTLY ONE: Based user review categorize into 'Positive Feedback' OR 'Negative Feedback' OR 'Constructive Feedback'.

    3. summary: Provide 3-5 bullet points starting with "• " covering:
    - Overall sentiment
    - Specific issues or praise mentioned
    - Key details about product/service

    4. actions: Provide 3-5 numbered action items starting with "1. ", "2. ", etc. covering:
    - Immediate actions needed
    - Investigation steps
    - Follow-up recommendations
    - Quality improvement suggestions

    Return ONLY the JSON object. No markdown, no explanations, no extra text."""
    try:
        response = get_client().chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_completion_tokens=2000,
            reasoning_effort="low",
            response_format={"type": "json_object"},
        )

        raw_text = (response.choices[0].message.content or "").strip()
        result = extract_json(raw_text)
        
        # Validate required fields
        required_fields = ["user_response", "conclusion", "summary", "actions"]
        for field in required_fields:
            if field not in result:
                raise ValueError(f"Missing field: {field}")
        
        # Normalize the response 
        result = normalize_response(result)
        
        return result

        

    except Exception as e:
        print("LLM ERROR:", e)
        return {
            "user_response": "Thanks for your feedback!",
            "conclusion": "System failed to conclude",
            "summary": "System failed to summarize.",
            "actions": "Manual review required."
        }
