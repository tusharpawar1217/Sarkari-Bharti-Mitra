"""
BharatGov AI - LLM Client

Unified client for different LLM providers (Groq, OpenAI, Anthropic, Gemini).
"""

import os
import json
from typing import Optional, Dict, Any, List
from loguru import logger

from app.config import settings


class LLMClient:
    """
    Unified LLM client supporting multiple providers.
    
    Supported providers:
    - Groq (default, free tier)
    - OpenAI
    - Anthropic
    - Google Gemini
    """
    
    def __init__(self, provider: Optional[str] = None):
        """
        Initialize LLM client.
        
        Args:
            provider: LLM provider to use (groq, openai, anthropic, gemini)
                     If None, uses settings.llm_provider
        """
        self.provider = provider or settings.llm_provider
        self.config = settings.get_llm_config()
        
        # Initialize provider-specific client
        self.client = None
        self._initialize_client()
        
        logger.info(f"LLM Client initialized with provider: {self.provider}")
    
    def _initialize_client(self):
        """Initialize the appropriate LLM client."""
        try:
            if self.provider == 'groq':
                from groq import Groq
                self.client = Groq(api_key=self.config['api_key'])
                self.model = self.config['model']
            
            elif self.provider == 'openai':
                from openai import OpenAI
                self.client = OpenAI(api_key=self.config['api_key'])
                self.model = self.config['model']
            
            elif self.provider == 'anthropic':
                from anthropic import Anthropic
                self.client = Anthropic(api_key=self.config['api_key'])
                self.model = self.config['model']
            
            elif self.provider == 'gemini':
                # Google Gemini setup would go here
                logger.warning("Gemini provider not fully implemented yet")
                self.client = None
                self.model = self.config['model']
            
            else:
                raise ValueError(f"Unsupported LLM provider: {self.provider}")
                
        except ImportError as e:
            logger.error(f"Failed to import {self.provider} library: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to initialize {self.provider} client: {e}")
            raise
    
    def generate(
        self,
        prompt: str,
        temperature: float = 0.1,
        max_tokens: int = 2000,
        json_mode: bool = True
    ) -> str:
        """
        Generate text completion.
        
        Args:
            prompt: Input prompt
            temperature: Sampling temperature (0.0 = deterministic, 1.0 = creative)
            max_tokens: Maximum tokens to generate
            json_mode: Whether to request JSON output
            
        Returns:
            Generated text
        """
        try:
            if self.provider == 'groq':
                response = self._generate_groq(prompt, temperature, max_tokens, json_mode)
            elif self.provider == 'openai':
                response = self._generate_openai(prompt, temperature, max_tokens, json_mode)
            elif self.provider == 'anthropic':
                response = self._generate_anthropic(prompt, temperature, max_tokens)
            else:
                raise ValueError(f"Provider {self.provider} not supported")
            
            return response
            
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            raise
    
    def _generate_groq(
        self,
        prompt: str,
        temperature: float,
        max_tokens: int,
        json_mode: bool
    ) -> str:
        """Generate using Groq."""
        messages = [
            {"role": "system", "content": "You are a helpful assistant that extracts structured information from documents."},
            {"role": "user", "content": prompt}
        ]
        
        kwargs = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        
        # Groq supports JSON mode
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        
        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content
    
    def _generate_openai(
        self,
        prompt: str,
        temperature: float,
        max_tokens: int,
        json_mode: bool
    ) -> str:
        """Generate using OpenAI."""
        messages = [
            {"role": "system", "content": "You are a helpful assistant that extracts structured information from documents."},
            {"role": "user", "content": prompt}
        ]
        
        kwargs = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        
        # OpenAI supports JSON mode
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        
        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content
    
    def _generate_anthropic(
        self,
        prompt: str,
        temperature: float,
        max_tokens: int
    ) -> str:
        """Generate using Anthropic Claude."""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return response.content[0].text
    
    def extract_json(
        self,
        prompt: str,
        temperature: float = 0.1,
        max_retries: int = 3
    ) -> Optional[Dict[str, Any]]:
        """
        Generate and parse JSON output.
        
        Args:
            prompt: Input prompt
            temperature: Sampling temperature
            max_retries: Number of retries on JSON parse failure
            
        Returns:
            Parsed JSON dictionary or None on failure
        """
        for attempt in range(max_retries):
            try:
                response = self.generate(
                    prompt=prompt,
                    temperature=temperature,
                    max_tokens=2000,
                    json_mode=True
                )
                
                # Parse JSON
                data = json.loads(response)
                return data
                
            except json.JSONDecodeError as e:
                logger.warning(f"JSON parse failed (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    # Try again with slightly higher temperature
                    temperature = min(temperature + 0.1, 0.5)
                    continue
                else:
                    logger.error("Failed to parse JSON after all retries")
                    return None
            
            except Exception as e:
                logger.error(f"LLM extraction failed: {e}")
                return None
        
        return None


# Convenience function
def get_llm_client(provider: Optional[str] = None) -> LLMClient:
    """
    Get LLM client instance.
    
    Args:
        provider: Optional provider override
        
    Returns:
        LLMClient instance
    """
    return LLMClient(provider=provider)
