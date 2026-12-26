# CI execution time

One opportunity in .github/workflows/ci.yml is to cache the Poetry environment. In Codex Cloud on Linux with CPython 3.12.14 and Poetry 2.5.3, two consecutive `time poetry install --no-interaction` runs with POETRY_CACHE_DIR=/tmp/c3cache took 6.950 s (empty cache, new environment, 29 installs) and 1.177 s (existing environment). The observed difference is 5.773 s before cache transfer costs. This single pair excludes queue time and Poetry bootstrap. Net savings on GitHub's Python 3.14 runner remain unmeasured.

Key the environment by OS, architecture, Python patch version, Poetry version and hashes of poetry.lock and pyproject.toml. Keep the install step on hits to install the project. Measure restoration and save overhead before adoption. The current setup-python step precedes Poetry installation, so enabling its Poetry cache requires adjusting the installation order.

The sole job runs make check once, cancels superseded ref runs and has a 15 minute timeout. No Nix, Cargo, forced serial builds, duplicate builds or explicit tool builds from source. Both actions use release tags matching actions.lock. No workflow edits.

WORKFLOW_ACTIONS_LOCK_NEEDED: no
