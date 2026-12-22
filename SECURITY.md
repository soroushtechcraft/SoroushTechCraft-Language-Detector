# Security Policy

## Supported versions

Security reports are accepted for the latest code on the `main` branch. SoroushTechCraft Language Detector is maintained as an evolving project; older commits and unreleased development snapshots may not receive security fixes.

## Reporting a vulnerability

Please do not publish exploitable details, credentials, personal data, or proof-of-concept payloads in public issues.

Use GitHub's **Report a vulnerability** option in the repository's Security tab when private vulnerability reporting is available. If that option is unavailable, contact the maintainer through the GitHub profile and request a private disclosure channel. Include:
- The affected commit or release and relevant Python, Streamlit, FastAPI, Whisper, FastText, and VoxLingua107 versions.
- A concise impact assessment and reproducible steps.
- Any safe logs or minimal proof needed to verify the issue.

Allow reasonable time for triage and a coordinated fix before public disclosure. Do not access, modify, or exfiltrate data that does not belong to you.

## Security scope and limitations

Audio and text supplied by users are untrusted and may contain personal information. Process them only with an appropriate lawful basis, avoid retaining recordings unnecessarily, validate upload size and media type, and review the license and provenance of every model and dataset.

## Maintainer practices

- Never commit API keys, bot tokens, passwords, private keys, or production configuration.
- Keep dependencies and GitHub Actions updated; review automated dependency alerts.
- Validate untrusted input and apply least-privilege access.
- Add regression tests for confirmed vulnerabilities.
- Do not claim a security audit or production readiness unless independently verified.
