"""
LLM Service for multi-provider AI model calls
Supports Anthropic Claude and Google Gemini
"""
import anthropic
import google.generativeai as genai
from typing import Optional, Dict, Any


class LLMService:
    """Unified interface for Claude and Gemini APIs"""
    
    def __init__(self, anthropic_key: Optional[str] = None, google_key: Optional[str] = None):
        self.anthropic_key = anthropic_key
        self.google_key = google_key
        self.anthropic_client = None
        self.gemini_configured = False
        
        if anthropic_key:
            self.anthropic_client = anthropic.Anthropic(api_key=anthropic_key)
        
        if google_key:
            genai.configure(api_key=google_key)
            self.gemini_configured = True
    
    def call_model(
        self, 
        model: str, 
        prompt: str, 
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> str:
        """
        Call an AI model with the given prompt
        
        Args:
            model: Model name (e.g., 'claude-sonnet-4-5-20250929', 'gemini-3-flash')
            prompt: User prompt
            system_prompt: Optional system prompt
            temperature: Temperature for randomness (0-1)
            max_tokens: Max tokens to generate
            
        Returns:
            Model response as string
        """
        if model.startswith('claude'):
            return self._call_claude(model, prompt, system_prompt, temperature, max_tokens)
        elif model.startswith('gemini'):
            return self._call_gemini(model, prompt, system_prompt, temperature, max_tokens)
        else:
            raise ValueError(f"Unsupported model: {model}")
    
    def _call_claude(
        self, 
        model: str, 
        prompt: str, 
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> str:
        """Call Anthropic Claude API"""
        if not self.anthropic_client:
            raise ValueError("Anthropic API key not configured")
        
        messages = [{"role": "user", "content": prompt}]
        
        kwargs = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        if system_prompt:
            kwargs["system"] = system_prompt
        
        response = self.anthropic_client.messages.create(**kwargs)
        return response.content[0].text
    
    def _call_gemini(
        self, 
        model: str, 
        prompt: str, 
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> str:
        """Call Google Gemini API"""
        if not self.gemini_configured:
            raise ValueError("Google API key not configured")
        
        # Initialize model
        generation_config = {
            "temperature": temperature,
            "max_output_tokens": max_tokens,
        }
        
        model_instance = genai.GenerativeModel(
            model_name=model,
            generation_config=generation_config,
            system_instruction=system_prompt if system_prompt else None
        )
        
        response = model_instance.generate_content(prompt)
        return response.text


# Available models - Claude 4.5 and Gemini 3
AVAILABLE_MODELS = {
    "claude-sonnet-4-5-20250929": "Claude 4.5 Sonnet",
    "claude-opus-4-5-20251101": "Claude 4.5 Opus",
    "gemini-3-flash-preview": "Gemini 3 Flash",
    "gemini-3-pro-preview": "Gemini 3 Pro"
}
