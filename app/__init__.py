# =============================================================================
# ClaudeRocks Application Package
# =============================================================================
# This file makes the 'app' directory a Python package.
#
# DECISION: Package Structure
# We organize the application into a package with sub-modules rather than a
# single monolithic file.
#
# ALTERNATIVES CONSIDERED:
# - Single file (main.py): Simple but becomes unmaintainable past ~200 lines
# - Flat structure (all modules in root): Works but harder to navigate
# - Domain-driven (users/, rocks/, notifications/): Better for large apps
#   but overkill for this size
#
# We chose a layered architecture (routes → services → models) because:
# 1. Clear separation of concerns
# 2. Easy to understand the data flow
# 3. Each layer can be tested independently
# 4. Common pattern that transfers to other frameworks
# =============================================================================
