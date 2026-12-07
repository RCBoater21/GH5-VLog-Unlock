# Publish to the existing GitHub repository

Target: **https://github.com/RCBoater21/GH5-VLog-Unlock** (already created; do not create another repository).

## GitHub connector permission

If ChatGPT reports `403 Resource not accessible by integration`, grant the GitHub connector access to **RCBoater21/GH5-VLog-Unlock** at:

https://github.com/apps/chatgpt-codex-connector/installations/select_target

In the GitHub installation settings, choose access to this specific repository (or grant it access to all repositories if you deliberately want that) and confirm the installation. This operation requires your action in GitHub. Then ask ChatGPT to retry publishing.

## Upload with Git and GitHub CLI (Windows PowerShell)

1. Extract the downloaded project ZIP. Open PowerShell **inside the extracted folder**.
2. Install [Git](https://git-scm.com/downloads/win) and [GitHub CLI](https://cli.github.com/) if needed.
3. Authenticate with `gh auth login`, then run:

```powershell
git init -b main
git add .
git commit -m "Document GH5 2.7 V-Log L reproduction"
git remote add origin https://github.com/RCBoater21/GH5-VLog-Unlock.git
git push -u origin main
```

If a local `main` already exists, inspect it before changing any history. An existing empty GitHub repository is expected to accept the initial push normally.

## Browser-only alternative

On the existing [GH5-VLog-Unlock](https://github.com/RCBoater21/GH5-VLog-Unlock) page, choose **uploading an existing file**, select the **extracted files and folders**, preserve `docs/`, `tools/`, `tests/`, and `.github/`, then commit to `main`. Do not upload the ZIP itself as the sole file.

Check the rendered README and action workflow after publishing. Do **not** add any personal camera `SERIAL.LST`, `ACTIVE.LST`, ROM dump, unique board ID, proprietary firmware, or license tokens.
