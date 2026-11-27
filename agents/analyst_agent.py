from functools import lru_cache

import config
from utils.prompts import ANALYST_PROMPT_TEMPLATE, REVISION_PROMPT_TEMPLATE


@lru_cache(maxsize=1)
def _get_groq_client():
    from groq import Groq

    return Groq(api_key=config.GROQ_API_KEY)


def generate_llm_response(prompt):
    from groq import APIStatusError

    if not config.GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    client = _get_groq_client()
    model_names = [config.GROQ_MODEL] + [
        model for model in config.GROQ_FALLBACK_MODELS
        if model != config.GROQ_MODEL
    ]
    last_retryable_error = None

    for model_name in model_names:
        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
            )
            return response.choices[0].message.content.strip()
        except APIStatusError as error:
            if error.status_code not in (429, 503):
                raise
            last_retryable_error = error

    raise RuntimeError(
        f"Groq rate-limited or unavailable for all configured models: {', '.join(model_names)}."
    ) from last_retryable_error

def format_context(chunks):
    if isinstance(chunks, str):
        return chunks
    context_parts = []
    for chunk in chunks:
        context_parts.append(f"[Page {chunk['page']} | Chunk {chunk['chunk_id']}]\n{chunk['text']}")
    return "\n\n".join(context_parts)

def analyze_research(question, chunks):
    context = format_context(chunks)
    prompt = ANALYST_PROMPT_TEMPLATE.format(context=context, question=question)
    return generate_llm_response(prompt)


def revise_answer(question, chunks, previous_answer, feedback):
    context = format_context(chunks)
    prompt = REVISION_PROMPT_TEMPLATE.format(
        context=context,
        question=question,
        previous_answer=previous_answer,
        feedback=feedback
    )
    return generate_llm_response(prompt)
