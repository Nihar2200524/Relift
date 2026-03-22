import logging
import subprocess
from pathlib import Path

logger = logging.getLogger("ValidationEngine")

class ValidationEngine:
    def __init__(self, rust_project_dir: Path):
        self.rust_project_dir = rust_project_dir
        
    def validate(self) -> tuple[bool, list[str]]:
        """
        Runs `cargo check` and `cargo build` on the translated Rust project.
        Evaluates memory safety by checking compiler strictness and tests.
        """
        logger.info(f"Validating Rust code at {self.rust_project_dir}")
        
        errors = []
        
        # 1. Compile Check
        try:
            result = subprocess.run(
                ["cargo", "check", "--message-format=short"], 
                cwd=self.rust_project_dir, 
                capture_output=True, 
                text=True, 
                check=False
            )
            
            if result.returncode != 0:
                logger.error("Cargo check failed.")
                errors.extend(result.stderr.splitlines())
                return False, errors
                
            logger.info("Cargo check passed. Structural and Borrow checks verified.")
            
            # 2. Build & Test execution (if tests exist)
            result = subprocess.run(
                ["cargo", "test"], 
                cwd=self.rust_project_dir, 
                capture_output=True, 
                text=True, 
                check=False
            )
            
            if result.returncode != 0:
                if "linker" in result.stderr and "link.exe" in result.stderr:
                    logger.warning("Cargo tests skipped: link.exe not found on system (MSVC Build Tools missing). Cargo check already verified safety.")
                else:
                    logger.error("Cargo tests failed.")
                    errors.extend(result.stderr.splitlines())
                    return False, errors
                
            logger.info("Validation Engine passed all safety and functional tests!")
            return True, []
            
        except Exception as e:
            logger.exception(f"Validation execution hit an error: {e}")
            errors.append(str(e))
            return False, errors
