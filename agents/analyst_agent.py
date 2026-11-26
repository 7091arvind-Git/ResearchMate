import os
import config
from rag.embeddings import get_client
from utils.prompts import ANALYST_PROMPT_TEMPLATE, REVISION_PROMPT_TEMPLATE


def _is_model_not_found_error(error):
    status_code = getattr(error, "code", None) or getattr(error, "status_code", None)
    error_text = str(error).lower()
    return (
        status_code == 404
        or "404" in error_text
        or "not_found" in error_text
        or "model not found" in error_text
        or "model is not found" in error_text
    )


def _list_generation_models(client):
    list_models = getattr(client.models, "list", None)
    if list_models is None:
        list_models = getattr(client.models, "list_models", None)
    if list_models is None:
        return []

    models = []
    for model in list_models():
        supported_actions = getattr(model, "supported_actions", None) or []
        supported_methods = getattr(model, "supported_generation_methods", None) or []
        capabilities = [str(value).lower() for value in (*supported_actions, *supported_methods)]
        name = getattr(model, "name", None)
        if name and any("generatecontent" in capability for capability in capabilities):
            name = name.removeprefix("models/")
            if name != config.GEMINI_MODEL:
                models.append(name)

    return sorted(
        set(models),
        key=lambda name: (
            "flash" not in name.lower(),
            "preview" in name.lower() or "experimental" in name.lower(),
            name.lower(),
        ),
    )


def _cache_generation_model(model_name):
    config.GEMINI_MODEL = model_name
    os.environ["GEMINI_MODEL"] = model_name


def generate_llm_response(client, prompt):
    model_name = config.GEMINI_MODEL
    try:
        response = client.models.generate_content(model=model_name, contents=prompt)
    except Exception as error:
        if not _is_model_not_found_error(error):
            raise
        try:
            fallback_models = _list_generation_models(client)
        except Exception as discovery_error:
            raise RuntimeError(
                f"Gemini model '{model_name}' was not found, and available models could not be listed. "
                "Check that GEMINI_API_KEY is valid and the Gemini API is enabled. "
                f"Model discovery error: {discovery_error}"
            ) from error

        for fallback_model in fallback_models:
            try:
                response = client.models.generate_content(
                    model=fallback_model,
                    contents=prompt
                )
                _cache_generation_model(fallback_model)
                break
            except Exception as fallback_error:
                if not _is_model_not_found_error(fallback_error):
                    raise
        else:
            raise RuntimeError(
                f"Gemini model '{model_name}' was not found, and no listed content-generation model worked. "
                "Check GEMINI_API_KEY and the models enabled for this API project."
            ) from error
    return response.text.strip()

def format_context(chunks):
    if isinstance(chunks, str):
        return chunks
    context_parts = []
    for chunk in chunks:
        context_parts.append(f"[Page {chunk['page']} | Chunk {chunk['chunk_id']}]\n{chunk['text']}")
    return "\n\n".join(context_parts)

def analyze_research(question, chunks, client=None, api_key=None):
    if client is None:
        client = get_client(api_key)
    context = format_context(chunks)
    prompt = ANALYST_PROMPT_TEMPLATE.format(context=context, question=question)
    return generate_llm_response(client, prompt)

def revise_answer(question, chunks, previous_answer, feedback, client=None, api_key=None):
    if client is None:
        client = get_client(api_key)
    context = format_context(chunks)
    prompt = REVISION_PROMPT_TEMPLATE.format(
        context=context,
        question=question,
        previous_answer=previous_answer,
        feedback=feedback
    )
    return generate_llm_response(client, prompt)
