# Git Workflow for Mercury Financial Agent

## Quick Start

### Initial Setup (Already Done)
- ✅ Git repository initialized
- ✅ Initial commit created
- ✅ `.gitignore` configured

## Daily Workflow

### 1. Check Status
```bash
git status
```

### 2. Add Changes
```bash
# Add specific files
git add app.py
git add database.py

# Or add all changes
git add .
```

### 3. Commit Changes
```bash
git commit -m "Descriptive message about your changes"
```

### 4. Push to Remote (if you have a remote repository)
```bash
git push origin main
```

## Best Practices

### Commit Messages
- Use clear, descriptive commit messages
- Start with a verb (Add, Fix, Update, Refactor, etc.)
- Examples:
  - `Add dynamic filtering functionality`
  - `Fix auto-refresh after file upload`
  - `Update categories configuration`
  - `Refactor database connection handling`

### Branching Strategy
For new features or major changes:
```bash
# Create a new branch
git checkout -b feature/new-feature-name

# Make your changes
# ... edit files ...

# Commit changes
git add .
git commit -m "Add new feature description"

# Switch back to main
git checkout main

# Merge your feature branch
git merge feature/new-feature-name

# Delete the feature branch (optional)
git branch -d feature/new-feature-name
```

### Ignored Files
The `.gitignore` file is configured to exclude:
- Python cache files (`__pycache__/`, `*.pyc`)
- Virtual environments (`venv/`, `.env`)
- Database files (`*.db`, `*.sqlite`)
- Large data files (but keeps sample data)
- IDE files (`.vscode/`, `.idea/`)
- OS files (`.DS_Store`, `Thumbs.db`)

## Common Commands

### View History
```bash
# See commit history
git log --oneline

# See changes in last commit
git show

# See changes in a specific file
git log -p app.py
```

### Undo Changes
```bash
# Undo changes in working directory
git checkout -- app.py

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Undo last commit (discard changes)
git reset --hard HEAD~1
```

### Stash Changes
```bash
# Save current changes temporarily
git stash

# Apply saved changes
git stash pop

# List stashed changes
git stash list
```

## Remote Repository Setup

If you want to push to GitHub/GitLab:

1. Create a repository on GitHub/GitLab
2. Add the remote:
   ```bash
   git remote add origin https://github.com/yourusername/mercury.git
   ```
3. Push your code:
   ```bash
   git push -u origin main
   ```

## Troubleshooting

### If you accidentally committed sensitive data:
```bash
# Remove file from last commit but keep it locally
git reset --soft HEAD~1
git reset HEAD sensitive_file.txt
git commit -m "Remove sensitive data"
```

### If you need to update .gitignore:
```bash
# Remove cached files that are now ignored
git rm -r --cached .
git add .
git commit -m "Update .gitignore"
``` 