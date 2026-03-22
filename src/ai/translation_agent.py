import logging
import requests
import json
import os
from pathlib import Path

logger = logging.getLogger("TranslationAgent")

class TranslationAgent:
    def __init__(self, original_path: Path, mir_model: dict, initial_rust_output: str):
        self.original_path = original_path
        self.mir_model = mir_model
        # initial_rust_output could be very minimal or just a template
        self.initial_rust_output = initial_rust_output
        self.api_key = os.environ.get("NVIDIA_API_KEY", "your_api_key_here")
        self.invoke_url = "https://integrate.api.nvidia.com/v1/chat/completions"

    def _call_llm(self, prompt: str) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json"
        }
        
        payload = {
            "model": "qwen/qwen3.5-122b-a10b",
            "messages": [
                {"role": "system", "content": "You are an expert systems engineer and C++ to Rust translator. Output ONLY the raw Rust code without markdown block wrappers like ```rust. Ensure the code is idiomatic, safe, and compiles."},
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 16384,
            "temperature": 0.60,
            "top_p": 0.95,
            "stream": False,
            "chat_template_kwargs": {"enable_thinking": False},
        }

        try:
            response = requests.post(self.invoke_url, headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            data = response.json()
            raw_content = data['choices'][0]['message']['content']
            
            # Clean up markdown if LLM still includes it
            if raw_content.startswith("```rust"):
                raw_content = raw_content[7:]
            elif raw_content.startswith("```"):
                raw_content = raw_content[3:]
                
            if raw_content.endswith("```"):
                raw_content = raw_content[:-3]
                
            return raw_content.strip()
            
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTPError checking LLM: {response.text}")
            raise e
        except Exception as e:
            logger.error(f"Failed to communicate with LLM: {e}")
            raise e

    def refine_translation(self) -> str:
        """
        Uses an LLM to generate idiomatic Rust code deterministically safely based on the original C codebase.
        """
        logger.info("Engaging AI Translation Agent via Nvidia API for precise conversion...")
        
        original_code = self.original_path.read_text()
        
        prompt = f"""
        Translate the EXACT following C/C++ codebase into idiomatic, safe Rust.
        CRITICAL CONSTRAINTS (DO NOT VIOLATE):
        1. DO NOT DELETE ANY FUNCTIONS or structures. Maintain the literal 1-1 line match in behavior.
        2. DO NOT output a simple "fn main() {{ println!(\"Hello, world!\"); }}" dummy template under any circumstance.
        3. Even if the codebase is massive, translate the entire file. Every single function MUST be translated.
        4. Completely eliminate raw pointers. Use safe iterators, `Vec`, slices, or references where memory mapping was done with arrays or pointers. Use `Box` or `Rc<RefCell<T>>` for trees/recursive structs.
        5. Translate any global mutable state into thread-safe `std::sync::atomic` structures.
        6. The resulting code MUST compile with 'cargo check'. 
        7. Provide ONLY the full raw Rust file contents, nothing else.

        Original C/C++ Code:
        {original_code}
        """

        try:
            refined_code = self._call_llm(prompt)
            return refined_code
        except Exception as e:
            logger.error(f"Translation agent hit an error, returning strictly base output. Error: {e}")
            return self.initial_rust_output
