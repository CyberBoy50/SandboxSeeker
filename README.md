# SandboxSeeker

Audit AI-agent config files in a repository **before** you open or trust it.
Modern attacks hide in `.claude/settings.json`, `.cursor/rules/`,
`.vscode/tasks.json` and MCP configs - auto-run tasks and setup scripts that
execute the moment a folder opens. SandboxSeeker scans those files for
pipe-to-shell downloads, recursive deletes, hardcoded secrets, credential
store access, external endpoints and folder-open auto-run, then gives a
trust verdict and a sandbox plan.

Inspired by gjazali/prison (Apache-2.0), a micro-VM isolation runtime for AI
coding tools that needs macOS or Linux+KVM. SandboxSeeker is original code
and takes the governance slice that runs anywhere: audit first, trust second.

## Quick start

Step 1 - clone and enter:
```bash
git clone https://github.com/CyberBoy50/SandboxSeeker.git
cd SandboxSeeker
```
Expected: a `SandboxSeeker` folder with `sandboxseeker/`, `examples/`, `tests/`.

Step 2 - audit the bundled risky example:
```bash
python3 -m sandboxseeker examples
```
Expected: critical/high findings for the pipe-to-shell auto-run task and a
`DO NOT TRUST` verdict.

Step 3 - audit any repo you cloned, with a sandbox plan:
```bash
python3 -m sandboxseeker /path/to/repo --plan
```
Expected: findings per config file, a verdict, and sandbox recommendations.

Step 4 - CI gate:
```bash
python3 -m sandboxseeker . --fail-on high
```
Expected: exit code 2 if any critical/high finding exists.

## Tests

```bash
python3 -m unittest discover -s tests -v
```
Expected: all tests pass.

## License

MIT - see LICENSE. Upstream inspiration credited above; no upstream code copied.
