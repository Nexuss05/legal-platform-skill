# Security policy

This repository contains an agent skill: documentation, templates and a few local helper scripts. It holds no secrets and runs no GitHub Actions. The scripts use only the Python standard library or run in your own browser, read your project and print a report; they send nothing over the network and change no files, except `license_scan.py --notices`, which writes the notices file you name.

If you find something that could put users at risk (for example an instruction that would leak personal data or credentials, weaken consent, or give legally harmful advice), please report it privately through **Security → Report a vulnerability** on this repository instead of opening a public issue.

Contributions are welcome as pull requests. The `main` branch is protected: changes are merged only after the owner's review, and force pushes and deletions are blocked.
