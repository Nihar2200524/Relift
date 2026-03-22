# ReLift: Rust-Centric Legacy Code Migration Framework

ReLift is a production-grade software system that runs on Windows and enables the safe, incremental migration of legacy C/C++ codebases into Rust, with conceptual support for Java.

## Architecture

1. **Orchestrator Engine**: Manages the pipeline, ranks files, and delegates tasks (Python).
2. **Static Analysis Engine**: Uses Clang (simulated) to parse C/C++ source code into a structured AST.
3. **MIR Builder**: Translates AST to Migration Intermediate Representation mapping ownership, mutability, lifetimes.
4. **Rust Backend Generator**: A standalone Rust executable that reads MIR JSON and outputs safe, idiomatic Rust code.
5. **Java Backend Generator**: A conceptual Python validator that determines if the pure-C code is completely stateless and safe to map directly to Java without manual memory management.
6. **AI Translation Agent**: Simulates LLM refinement on top of the deterministic Backend generation prompt templates.
7. **Validation & Testing Engine**: Compiles the final Rust artifacts to guarantee no borrow-checker or memory safety violations.
8. **Repair Agent**: In an AI-loop, feeds Rust compiler errors back to the model to attempt to iteratively apply repairs until tests pass.

## Requirements
* Windows OS
* Python 3.11+
* Cargo toolchain (Rust)

## Setup
```powershell
.\scripts\setup.ps1
```

## Running the Demo

Test migrating the Unsafe C Code to Rust:
```powershell
python relift.py migrate --input demo_unsafe.c --target rust --verbose
```
*Expected Output: Rust migration succeeds, replacing malloc/free with Vec and safely porting pointers to Rust references/Atomics, and the Rust compilation step verifies the safety.*

Test testing conceptual validation constraint bounds for Java with the Unsafe C module (Will be REJECTED):
```powershell
python relift.py migrate --input demo_unsafe.c --target java --verbose
```
*Expected Output: Code rejected due to mutable raw pointers and memory allocation.*

Test migrating the Pure Logic C module to conceptual Java:
```powershell
python relift.py migrate --input demo_logic.c --target java --verbose
```
*Expected Output: Validation succeeds, stateless Java module is outputted.*

## Demonstration
Check `/rust_output` and `/java_output` folders after execution!
