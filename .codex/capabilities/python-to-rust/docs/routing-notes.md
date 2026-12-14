# Python to Rust capability routing

Route requests here when the user asks to port Python code to Rust, migrate a Python package or app, build a PyO3 replacement, or improve Python performance by moving measured hot paths to Rust.

Use the global `python-to-rust` skill as the entry point. Prefer the upstream `rust-anything` CLI or MCP workflow for source analysis, PyO3 bridging, behavior recording, replay, gates, benchmarks, and whole-app migration. Keep planning-only requests read-only. Keep ordinary Python development and Rust-only development on their normal routes unless a Python-to-Rust migration is part of the request.

The capability should report evidence and limits separately: fixture results do not establish broad real-project compatibility, and a passing behavior gate does not establish a speedup unless the bridge-inclusive benchmark supports it.
