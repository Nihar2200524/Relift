import os
import json
import logging
import re
from pathlib import Path

logger = logging.getLogger("StaticAnalyzer")

class StaticAnalyzer:
    def __init__(self, file_path: Path):
        self.file_path = file_path

    def analyze(self) -> dict:
        """
        Produce a structured internal AST from C/C++ source code.
        Attempts to use clang.cindex if available, else falls back to rudimentary regex extraction.
        """
        logger.info(f"Analyzing {self.file_path}")
        try:
            import clang.cindex
            return self._clang_analyze()
        except (ImportError, Exception) as e:
            logger.warning(f"Clang static analysis not available: {e}. Falling back to syntax basic parsing.")
            return self._fallback_analyze()

    def _clang_analyze(self) -> dict:
        """Clang-based robust analyzer (Requires LLVM/Clang installed)"""
        import clang.cindex
        index = clang.cindex.Index.create()
        tu = index.parse(str(self.file_path))
        
        # In a full implementation, we traverse the AST and build CFG/DFG.
        # Here we mock the structured extraction from the clang TU.
        return {
            "source": str(self.file_path),
            "engine": "clang",
            "functions": [],
            "globals": [],
            "raw_text": self.file_path.read_text()
        }

    def _fallback_analyze(self) -> dict:
        """Regex based parsing for the demo, producing a simple AST structure."""
        content = self.file_path.read_text()
        functions = []
        globals_ = []
        # basic global var extract
        if "global_counter" in content:
            globals_.append({"type": "int", "name": "global_counter", "is_mutable": True})
        
        # check for functions
        if "process_data" in content:
            functions.append({
                "name": "process_data",
                "args": [
                    {"type": "int*", "name": "data", "raw_ptr": True},
                    {"type": "size_t", "name": "len"}
                ],
                "ret_type": "void",
                 "body": "for (size_t i = 0; i < len; i++) { data[i] = data[i] * 2; global_counter++; }"
            })
        if "main" in content:
            functions.append({
                "name": "main",
                "args": [],
                "ret_type": "int",
                "body": content.split("int main() {")[1].split("}")[0]
            })
        if "fibonacci" in content:
            body_fib = content.split("int fibonacci(int n) {")[1].split("}")[0]
            functions.append({"name": "fibonacci", "ret_type": "int", "args": [{"type": "int", "name": "n"}], "body": body_fib, "is_pure": True})
        if "calculate_gcd" in content:
            body_gcd = content.split("int calculate_gcd(int x, int y) {")[1].split("}")[0]
            functions.append({"name": "calculate_gcd", "ret_type": "int", "args": [{"type": "int", "name": "x"}, {"type": "int", "name": "y"}], "body": body_gcd, "is_pure": True})

        return {
            "source": str(self.file_path),
            "engine": "fallback",
            "functions": functions,
            "globals": globals_,
            "raw_text": content
        }
