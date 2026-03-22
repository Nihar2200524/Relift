import argparse
import sys
from pathlib import Path

from src.orchestrator.engine import OrchestratorEngine

def main():
    parser = argparse.ArgumentParser(description="ReLift: Rust-Centric Legacy Code Migration Framework")
    parser.add_argument("command", choices=["migrate"], help="Command to execute")
    parser.add_argument("--input", required=True, type=str, help="Path to legacy C/C++ module or file")
    parser.add_argument("--target", required=True, choices=["rust", "java"], help="Target language")
    parser.add_argument("--module", action="store_true", help="Migrate as a module")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")
    parser.add_argument("--dry-run", action="store_true", help="Run without making actual changes")
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: Input path {args.input} does not exist.")
        sys.exit(1)
        
    engine = OrchestratorEngine(
        input_path=input_path,
        target=args.target,
        is_module=args.module,
        verbose=args.verbose,
        dry_run=args.dry_run
    )
    
    if args.command == "migrate":
        success = engine.run_migration_pipeline()
        if success:
            print("Migration completed successfully.")
            sys.exit(0)
        else:
            print("Migration failed.")
            sys.exit(1)

if __name__ == "__main__":
    main()
