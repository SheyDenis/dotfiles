# Project-local dependencies

When adding dependency consumption (`conan`, `uv`, `node`, etc.), tooling or scripts to a project, always have it install the dependencies and create the environment inside the project, never in global or user-level locations.

- `conan`: use `./build/conan` as the Conan home, not `~/.conan` or `~/.conan2` (set `CONAN_HOME`, or `CONAN_USER_HOME` for Conan 1, to an absolute path derived from the project root).
- `node`: `./node_modules`, with no global installs (`npm install -g`).
- Python (`uv`, etc.): `./.venv`, with no installs into the system or user Python (`pip install --user`, `uv pip install --system`).
- Other package managers and tools: the same principle, using their project-local option.

Build this into the project's scripts and configs, so that it also applies to people running them without any manual environment setup.
