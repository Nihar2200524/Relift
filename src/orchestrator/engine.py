import os
import sys
import logging
from pathlib import Path
import subprocess
import json

from src.analysis.static_analyzer import StaticAnalyzer
from src.mir.builder import MIRBuilder
from src.ai.translation_agent import TranslationAgent
from src.validation.tester import ValidationEngine
from src.ai.repair_agent import RepairAgent
from src.java_backend.validator import JavaValidator

class OrchestratorEngine:
    def __init__(self, input_path: Path, target: str, is_module: bool, verbose: bool, dry_run: bool):
        self.input_path = input_path
        self.target = target
        self.is_module = is_module
        self.verbose = verbose
        self.dry_run = dry_run
        
        # Directories
        self.project_root = Path.cwd()
        self.analyzed_data_dir = self.project_root / "analyzed_data"
        self.mir_dir = self.project_root / "mir"
        self.rust_output_dir = self.project_root / "rust_output"
        self.java_output_dir = self.project_root / "java_output"
        self.logs_dir = self.project_root / "logs"
        self.reports_dir = self.project_root / "reports"
        
        self._setup_directories()
        self._setup_logging()

    def _setup_directories(self):
        for dir_path in [self.analyzed_data_dir, self.mir_dir, self.rust_output_dir, self.java_output_dir, self.logs_dir, self.reports_dir]:
            dir_path.mkdir(exist_ok=True, parents=True)

    def _setup_logging(self):
        level = logging.DEBUG if self.verbose else logging.INFO
        logging.basicConfig(
            level=level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.logs_dir / "migration.log"),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger("Orchestrator")

    def run_migration_pipeline(self) -> bool:
        self.logger.info(f"Starting migration of {self.input_path} to {self.target}...")
        
        if self.dry_run:
            self.logger.info("DRY RUN enabled. No files will be generated.")
            
        try:
            # 1. Static Analysis
            self.logger.info("Step 1: Running Static Analysis Engine")
            analyzer = StaticAnalyzer(self.input_path)
            ast_data = analyzer.analyze()
            with open(self.analyzed_data_dir / "ast_data.json", 'w') as f:
                json.dump(ast_data, f, indent=4)
                
            # 2. MIR Building
            self.logger.info("Step 2: Building Migration Intermediate Representation (MIR)")
            mir_builder = MIRBuilder(ast_data)
            mir_model = mir_builder.build()
            mir_file = self.mir_dir / "module_mir.json"
            with open(mir_file, 'w') as f:
                json.dump(mir_model, f, indent=4)
                
            if self.target == "java":
                self.logger.info("Step 3 (Java): Running Java Validation & Formatting")
                java_validator = JavaValidator(mir_model, self.input_path)
                result, java_code = java_validator.validate_and_generate()
                if result:
                    self.logger.info("Java validation successful. Generating Java output.")
                    if not self.dry_run:
                        out_file = self.java_output_dir / "Output.java"
                        with open(out_file, "w") as f:
                            f.write(java_code)
                    return True
                else:
                    self.logger.error(f"Java validation rejected code constraints.")
                    with open(self.reports_dir / "java_rejection.json", 'w') as f:
                        json.dump(java_code, f, indent=4) # java_code holds report if failed
                    return False
                    
            elif self.target == "rust":
                # 3. Target Code Generation
                self.logger.info("Step 3: Target Code Generation (Rust Backend & AI)")
                
                # We generate base code via Rust Backend
                self.logger.info("Invoking Rust Backend generator from MIR...")
                rust_backend_exe = self.project_root / "src" / "rust_backend" / "generator.py"
                
                result = subprocess.run([sys.executable, str(rust_backend_exe), str(mir_file)], capture_output=True, text=True, check=True)
                initial_rust_code = result.stdout
                
                translation_agent = TranslationAgent(self.input_path, mir_model, initial_rust_code)
                translated_rust_code = translation_agent.refine_translation()
                
                rust_out_file = self.rust_output_dir / "src" / "main.rs"
                if not self.dry_run:
                    rust_out_file.parent.mkdir(parents=True, exist_ok=True)
                    with open(rust_out_file, 'w') as f:
                        f.write(translated_rust_code)
                        
                    # Also write Cargo.toml
                    with open(self.rust_output_dir / "Cargo.toml", "w") as f:
                        f.write('[package]\nname = "migrated_rust"\nversion = "0.1.0"\nedition = "2021"\n\n[dependencies]\n')
                
                # 4. Validation & Testing
                self.logger.info("Step 4: Validation Engine")
                validator = ValidationEngine(self.rust_output_dir)
                is_valid, errors = validator.validate()
                
                # 5. Repair Loop
                if not is_valid:
                    self.logger.warning("Initial validation failed. Engaging Repair Agent...")
                    repair_agent = RepairAgent(translated_rust_code, errors)
                    retry_limit = 3
                    for attempt in range(retry_limit):
                        self.logger.info(f"Repair attempt {attempt + 1}/{retry_limit}")
                        repaired_code = repair_agent.attempt_repair()
                        if not self.dry_run:
                            with open(rust_out_file, 'w') as f:
                                f.write(repaired_code)
                        is_valid, errors = validator.validate()
                        if is_valid:
                            self.logger.info("Repair successful!")
                            break
                        else:
                            repair_agent.errors = errors
                    
                    if not is_valid:
                        self.logger.error("Failed to repair Rust code within retry limit.")
                        return False

                self.logger.info("Migration strictly tested and passed for Rust target.")
                
                # USER FEATURE: Save a copy to 'translated_codes' under project root
                if not self.dry_run:
                    converted_dir = self.project_root / "translated_codes"
                    converted_dir.mkdir(exist_ok=True)
                    final_file_name = self.input_path.stem + ".rs"
                    final_path = converted_dir / final_file_name
                    final_path.write_text(rust_out_file.read_text())
                    self.logger.info(f"Final safe Rust file saved to: {final_path}")
                
                return True

        except Exception as e:
            self.logger.exception(f"Pipeline failed with exception: {str(e)}")
            return False
