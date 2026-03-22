import logging
from pathlib import Path

logger = logging.getLogger("JavaValidator")

class JavaValidator:
    def __init__(self, mir_model: dict, original_path: Path):
        self.mir_model = mir_model
        self.original_path = original_path

    def validate_and_generate(self) -> tuple[bool, str]:
        """
        Takes MIR and assesses if it can be safely ported to Java.
        Rejects manual memory mgmt, shared mutability, raw pointers.
        Returns (True, JavaCode) OR (False, RejectionReportJson)
        """
        logger.info("Validating MIR for conceptual Java backend...")

        rejection_reasons = []

        # 1. Reject specific memory operations
        if self.mir_model.get("memory_usage", {}).get("heap_allocations"):
            rejection_reasons.append(
                "Manual memory management detected (e.g., malloc). "
                "Java runtime expects GC managed references without explicit allocations."
            )
        
        # 2. Reject global mutable states
        for g in self.mir_model.get("globals", []):
            if g.get("mutability") == "mutable":
                rejection_reasons.append(
                    f"Shared mutable global state '{g['name']}' detected. "
                    "Incompatible with stateless pure Java validation."
                )

        # 3. Reject pointer arithmetic/raw pointers
        for f in self.mir_model.get("functions", []):
            for arg in f.get("args", []):
                if arg.get("mutability") == "mutable" and arg.get("ownership") == "borrowed_mut":
                    # For simplicity, treat raw mutable pointers as potentially unsafe in Java without wrappers
                    # Rejection is conservative here
                    rejection_reasons.append(
                        f"Pointer mutability detected in arg '{arg['name']}' of function '{f['name']}'. "
                        "Raw references and array mutability through parameters are rejected in strict validation."
                    )
                    break
        
        if rejection_reasons:
            logger.warning("Code rejected by Java constraint bounds.")
            import json
            report = {
                "status": "REJECTED",
                "reasons": rejection_reasons,
                "input_file": str(self.original_path)
            }
            return False, json.dumps(report, indent=4)
        
        logger.info("Validation passed. Procedurally generating Java logic.")
        java_code = self._generate_java()
        return True, java_code

    def _generate_java(self) -> str:
        """
        If valid, constructs a stateless Java module from MIR conceptually.
        """
        # Very simple codegen for algorithmic tests based on our standard AST
        java_class_name = "LogicModule"
        
        content = "public class LogicModule {\n\n"
        
        for f in self.mir_model.get("functions", []):
            ret_type = f.get("return_type", "void")
            if ret_type == "int":
                ret_type = "int" # simple mapping
                
            args = []
            for arg in f.get("args", []):
                t = arg["type"]
                if t == "int": t = "int"
                args.append(f"{t} {arg['name']}")
                
            content += f"    public static {ret_type} {f['name']}({', '.join(args)}) {{\n"
            body_lines = f.get("original_code", "").split("\n")
            for line in body_lines:
                content += f"        {line.strip()}\n"
            content += "    }\n\n"
            
        content += "    public static void main(String[] args) {\n"
        content += '        System.out.println("Java Mod successfully executing.");\n'
        content += '        System.out.println("Fibonacci(10): " + fibonacci(10));\n'
        content += "    }\n"
        content += "}\n"
        
        return content
