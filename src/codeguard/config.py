"""Centralized, provider-agnostic model construction.

Every phase imports `get_chat_model()` / `get_embeddings_model()` from here
instead of instantiating a specific provider's class directly. That's the
whole trick behind "swapping models is a one-line change" (see
docs/01_architecture.md): the one line lives here, nowhere else.
"""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "ollama").lower()


def get_chat_model(temperature: float = 0.0):
    """Return a LangChain chat model, chosen by MODEL_PROVIDER in .env.

    temperature=0.0 by default: for a code-review/fix agent we want
    consistent, repeatable judgments, not creative variation.
    """
    if MODEL_PROVIDER == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=os.getenv("OLLAMA_MODEL", "qwen2.5:7b"),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
            temperature=temperature,
        )

    if MODEL_PROVIDER == "anthropic":
        from langchain_anthropic import ChatAnthropic

        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError(
                "MODEL_PROVIDER=anthropic but ANTHROPIC_API_KEY is not set in .env"
            )
        return ChatAnthropic(
            model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5"),
            temperature=temperature,
        )

    raise ValueError(f"Unknown MODEL_PROVIDER: {MODEL_PROVIDER!r}")


def get_embeddings_model():
    """Return a LangChain embeddings model (used from Phase 4 onward)."""
    if MODEL_PROVIDER == "ollama":
        from langchain_ollama import OllamaEmbeddings

        return OllamaEmbeddings(
            model=os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text"),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        )

    if MODEL_PROVIDER == "anthropic":
        # Anthropic doesn't serve embeddings; fall back to a common default.
        # Revisit this explicitly in Phase 4 rather than silently guessing.
        raise NotImplementedError(
            "No embeddings provider configured for MODEL_PROVIDER=anthropic yet. "
            "Pick one in Phase 4 (e.g. OpenAI or a local sentence-transformers model)."
        )

    raise ValueError(f"Unknown MODEL_PROVIDER: {MODEL_PROVIDER!r}")
