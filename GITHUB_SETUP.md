# GitHub Setup & Project Push Guide

Follow these steps to install Git, configure GitHub authentication globally, and push this project to your GitHub repository.

## 1. Install Git

If you haven't installed Git yet:

**Windows:**

1. Download the installer from [git-scm.com/download/win](https://git-scm.com/download/win).
2. Run the installer and accept the default settings (just keep clicking "Next").
3. Open a new Terminal (PowerShell or Command Prompt) and verify installation:

   ```powershell
   git --version
   ```

**Mac:**

1. Open Terminal.
2. Run: `git --version` (if not installed, it will prompt you to install Xcode Command Line Tools, say yes).
   *Alternatively*, install via Homebrew: `brew install git`

## 2. Configure Git Globally (One-time setup)

Tell Git who you are. This name and email will appear on your commits.

```powershell
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

## 3. Authenticate with GitHub

### Option A: Using GitHub CLI (`gh`) - **Recommended**

1. Download GitHub CLI from [cli.github.com](https://cli.github.com/).
2. Run config login:

   ```powershell
   gh auth login
   ```

3. Select `GitHub.com` -> `HTTPS` -> `Yes` (authenticate with browser).
4. Follow the prompts to log in via your browser.

### Option B: Using Personal Access Token (Classic)

If you don't want to install the CLI:

1. Go to GitHub -> Settings -> Developer Settings -> Personal Access Tokens -> Tokens (classic).
2. Generate a new token with `repo` permissions.
3. Copy the token (it starts with `ghp_...`).
4. When you push code later, use your username and **paste this token** as the password.

## 4. Push This Project to GitHub

Since I have already initialized the repo locally for you, you just need to sync it.

**In your project folder (`e:\projects\apex`):**

1. **Verify the remote is correct:**

   ```powershell
   git remote -v
   ```

   *Should show: `https://github.com/DINGZTRADER/apex.git`*

2. **Push the code:**

   ```powershell
   git push -u origin main
   ```

   *If asked for authentication, use the method from Step 3.*

---

## Troubleshooting "Credential Helper" Errors

If you see error: `'credential-manager-core' is not a git command`:

1. Run:

   ```powershell
   git config --global --unset credential.helper
   ```

2. Then install the **Git Credential Manager**:
   - It usually comes with Git for Windows. Re-running the Git installer can fix this.
