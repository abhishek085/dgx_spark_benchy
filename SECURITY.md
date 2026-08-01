# Security Policy

## Reporting a Vulnerability

We take the security of this project seriously. If you discover a security vulnerability, please report it privately:

- Open a **private security advisory** on GitHub: go to the repo → **Security** tab → **Report a vulnerability**
- Or email: (see contact in profile)

## What this project is not

This is a **benchmarking tool**, not a security tool, authentication system, or network service. The primary security considerations are:

1. **Network endpoints**: The `--endpoint` flag sends requests to whatever server you point it at. Only benchmark against servers you trust or own.
2. **Code execution**: The `code_exec` grader executes code returned by models. Only use this with models you trust — it is the most dangerous grader.
3. **Model data**: Models are loaded from Hugging Face, local disk, or any source you specify. Supply vetted models only.

## Supported Versions

| Version | Security Updates |
|---------|-----------------|
| Latest (main) | ✅ Active |
| Older releases | ❌ No longer maintained |
