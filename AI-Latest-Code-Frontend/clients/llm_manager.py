#!/usr/bin/env python3
"""
LLM Manager - Handles all LLM provider configurations and selections
Supports: OpenAI, Groq, Phi3Mini (Ollama), Claude, Gemini, GitHub Copilot
"""

import os
from typing import Optional, Dict, Any


class LLMManager:
    """Manages LLM provider selection and API calls"""
    
    SUPPORTED_PROVIDERS = {
        'openai': ['gpt-4', 'gpt-3.5-turbo', 'gpt-4-turbo'],
        'groq': ['llama3-70b', 'mixtral-8x7b', 'gemma-7b'],
        'phi3mini': ['phi3:mini'],
        'claude': ['claude-3-opus', 'claude-3-sonnet'],
        'gemini': ['gemini-pro'],
        'copilot': ['gpt-4', 'gpt-3.5-turbo']
    }
    
    def __init__(self, provider: str = 'phi3mini', api_key: Optional[str] = None, model: Optional[str] = None):
        """
        Initialize LLM Manager
        
        Args:
            provider: LLM provider name (openai, groq, phi3mini, claude, gemini)
            api_key: API key for the provider (if required)
            model: Specific model to use
        """
        self.provider = provider.lower()
        self.api_key = api_key or self._get_api_key()
        self.model = model or self._get_default_model()
        self.client = None
        
        self._initialize_client()
    
    def _get_api_key(self) -> Optional[str]:
        """Get API key from environment"""
        key_map = {
            'openai': 'OPENAI_API_KEY',
            'groq': 'GROQ_API_KEY',
            'claude': 'ANTHROPIC_API_KEY',
            'gemini': 'GEMINI_API_KEY',
            'copilot': 'GITHUB_TOKEN'
        }
        env_var = key_map.get(self.provider)
        return os.getenv(env_var) if env_var else None
    
    def _get_default_model(self) -> str:
        """Get default model for provider"""
        defaults = {
            'openai': 'gpt-3.5-turbo',
            'groq': 'llama3-70b',
            'phi3mini': 'phi3:mini',
            'claude': 'claude-3-sonnet',
            'gemini': 'gemini-pro',
            'copilot': 'gpt-4'
        }
        return defaults.get(self.provider, 'gpt-3.5-turbo')
    
    def _initialize_client(self):
        """Initialize the LLM client based on provider"""
        try:
            if self.provider == 'openai':
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
            
            elif self.provider == 'groq':
                from groq import Groq
                self.client = Groq(api_key=self.api_key)
            
            elif self.provider == 'phi3mini':
                import ollama
                self.client = ollama
            
            elif self.provider == 'claude':
                from anthropic import Anthropic
                self.client = Anthropic(api_key=self.api_key)
            
            elif self.provider == 'gemini':
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self.client = genai
            
            elif self.provider == 'copilot':
                # GitHub Copilot uses OpenAI-compatible API
                from openai import OpenAI
                self.client = OpenAI(
                    base_url="https://api.githubcopilot.com",
                    api_key=self.api_key
                )
            
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")
        
        except ImportError as e:
            raise ImportError(f"Provider '{self.provider}' requires additional packages: {e}")
    
    def chat(self, message: str, context: Optional[str] = None) -> str:
        """
        Send chat message to LLM
        
        Args:
            message: User message
            context: Optional context to include
            
        Returns:
            LLM response text
        """
        full_message = f"{context}\n\n{message}" if context else message
        
        try:
            if self.provider == 'openai':
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": full_message}]
                )
                return response.choices[0].message.content
            
            elif self.provider == 'groq':
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": full_message}]
                )
                return response.choices[0].message.content
            
            elif self.provider == 'phi3mini':
                response = self.client.chat(
                    model=self.model,
                    messages=[{"role": "user", "content": full_message}]
                )
                return response['message']['content']
            
            elif self.provider == 'claude':
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=1024,
                    messages=[{"role": "user", "content": full_message}]
                )
                return response.content[0].text
            
            elif self.provider == 'gemini':
                model = self.client.GenerativeModel(self.model)
                response = model.generate_content(full_message)
                return response.text
            
            elif self.provider == 'copilot':
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": full_message}]
                )
                return response.choices[0].message.content
        
        except Exception as e:
            return f"Error communicating with {self.provider}: {str(e)}"
    
    def get_info(self) -> Dict[str, Any]:
        """Get LLM manager information"""
        return {
            'provider': self.provider,
            'model': self.model,
            'has_api_key': bool(self.api_key),
            'supported_models': self.SUPPORTED_PROVIDERS.get(self.provider, [])
        }
