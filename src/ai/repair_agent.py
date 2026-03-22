import logging
import requests
import json
import os

logger = logging.getLogger("RepairAgent")

class RepairAgent:
    def __init__(self, current_code: str, errors: list[str]):
        self.current_code = current_code
        self.errors = errors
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
                {"role": "system", "content": "You are a senior Rust engineer tasked with fixing broken Rust code. You will be provided the code and compiler errors. Fix them and respond ONLY with the raw, corrected Rust source code (no markdown code blocks, no explanations)."},
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 16384,
            "temperature": 0.40,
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

    def attempt_repair(self) -> str:
        """
        Feeds compilation/validation errors to the LLM to patch the translated Rust code.
        """
        logger.info(f"Attempting to repair errors via NVIDIA LLM loop...")
        
        error_string = "\\n".join(self.errors)
        
        prompt = f"""
        Fix the following Rust code.
        CRITICAL RULES:
        1. DO NOT DELETE ANY FUNCTIONS OR LOGIC to fix the code. If a function is broken, apply the correct Rust lifetime/Box/mutability fix.
        2. NEVER output a simplified "fn main() {{ println!(\"Hello, world!\"); }}" skeleton under any circumstance.
        3. You must keep the entirety of the file intact, only fixing the specific lines that failed `cargo check`.
        
        Errors returned by cargo check:
        {error_string}

        Current Code:
        {self.current_code}
        """

        try:
            repaired_code = self._call_llm(prompt)
            return repaired_code
        except Exception as e:
            logger.error(f"Failed to repair via LLM. Exception: {e}")
            return self.current_code
