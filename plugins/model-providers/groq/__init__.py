"""Groq provider profile — ultra-fast inference with free tier."""

from providers import register_provider
from providers.base import ProviderProfile

groq = ProviderProfile(
    name="groq",
    aliases=("groqcloud",),
    env_vars=("GROQ_API_KEY",),
    display_name="Groq",
    description="Groq — ultra-fast LPU inference",
    signup_url="https://console.groq.com/",
    fallback_models=(
        "llama-3.3-70b-versatile",
        "llama-3.1-8b-instant",
        "groq/compound",
        "groq/compound-mini",
    ),
    base_url="https://api.groq.com/openai/v1",
    default_max_tokens=8192,
    default_aux_model="llama-3.1-8b-instant",
)

register_provider(groq)
