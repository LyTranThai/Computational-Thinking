# Security and Secret Management Rules

## 1. Absolute Prohibition of Hardcoded Secrets & API Keys
- **No Hardcoded Credentials**: Under NO circumstances should any API key, access token, secret passphrase, private key, or credential be hardcoded directly into `.py`, `.ipynb`, `.json`, `.yaml`, `.sh`, or any source code file.
- **Environment Variable Requirement**: All secrets and API credentials MUST be retrieved strictly at runtime via environment variables using `os.getenv("KEY_NAME")`, `os.environ.get("KEY_NAME")`, or `dotenv.load_dotenv()`.
- **Git & Repository Protection**:
  - The `.env` file containing live secrets must never be tracked by version control.
  - Verify that `.env`, `*.env`, `.env.local`, and credential files are explicitly declared in `.gitignore`.
  - Only `.env.example` or `example.env` containing sanitized dummy placeholders (e.g. `GOOGLE_API_KEY='your_key_here'`) may be committed.

## 2. Prevention of Credential Leakage in Outputs & Logs
- **No Logging of Raw Secrets**: Never print, log, or serialize unmasked API keys or secrets in standard output (`stdout`), standard error (`stderr`), notebook outputs, debug traces, or error reports.
- **Masking Standard**: When verifying that a key is present or diagnostics are displayed, always mask the key (e.g., display only the last 4 characters: `****` + `key[-4:]` or `True`/`False` for presence).

## 3. Safe Deserialization Practices
- **Unsafe Pickle Prohibition**: Avoid using `pickle.load()` or `pickle.loads()` on untrusted external inputs or serialized data from untrusted networks. Pickle execution can lead to arbitrary code execution (RCE).
- **Safe Loaders for YAML**: Always use `yaml.safe_load()` instead of `yaml.load()` to prevent arbitrary object instantiation.

## 4. Injection & Dynamic Code Execution Defense
- **Prohibit Unsafe `eval()` and `exec()`**: Never use `eval()`, `exec()`, or `compile()` on dynamic user input or untrusted LLM-generated strings without isolated sandboxing.
- **Prevent Shell Injection**: Avoid `subprocess.run(..., shell=True)` with string interpolation or concatenation. Always pass arguments as a list of strings (`shell=False`) or use explicit parameterization.
- **SQL / Query Injection**: Use parameterized queries or ORM bindings when interacting with databases; never concatenate raw user inputs into query strings.

## 5. Path Traversal & File System Boundaries
- **Path Sanitization**: Validate and resolve all file paths using `pathlib.Path.resolve()`. Ensure paths remain within designated directories (e.g., workspace, project root) to prevent Directory Traversal attacks (`../` exploits).
- **Safe File Writing**: Avoid overwriting critical system files or unintended target files without explicit path verification.

## 6. Network, TLS & SSRF Guardrails
- **Enforce TLS Verification**: Never set `verify=False` in HTTP clients (`requests`, `httpx`, `aiohttp`, etc.). Disabling SSL/TLS certificate verification exposes communication to Man-in-the-Middle (MITM) attacks.
- **Tool-Call / SSRF Guardrails**: Restrict web-fetching, crawling, or search tools from querying internal network endpoints (e.g., `localhost`, `127.0.0.1`, `169.254.169.254` cloud metadata endpoints).

## 7. AI Agent Execution Guardrails
- **Loop Limits**: Always configure recursion limits or step limits (`recursion_limit`, `max_iterations`) on LangChain and LangGraph agents to prevent infinite tool-calling loops and API quota exhaustion.
- **Timeouts**: Configure explicit request timeouts (`request_timeout` or `timeout`) on LLM initializations and tool invocations to avoid indefinitely hanging processes.
