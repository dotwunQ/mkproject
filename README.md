# mkproject

Project scaffolder for common DevOps project types. Creates a fully-structured project directory with all boilerplate: source files, README, LICENSE, .gitignore, CI config, and optional git init + GitHub repo creation.

## Features

- Three project types: `python-tool`, `terraform-module`, `docker-stack`
- Auto-populates author from `git config user.name`
- Optional `git init` with initial commit
- Optional GitHub repo creation via API (`GITHUB_TOKEN`)
- No external dependencies

## Install

No dependencies required. Copy `mkproject.py` to your PATH:

```bash
chmod +x mkproject.py
cp mkproject.py ~/.local/bin/mkproject
```

## Usage

```bash
# Python CLI tool
mkproject myapp --type python-tool

# With description and GitHub repo
mkproject myapp --type python-tool --description "My awesome CLI" --github

# Docker Compose stack
mkproject mystack --type docker-stack --description "My web app"

# Terraform module
mkproject mymod --type terraform-module --author "Jane Doe"

# Skip git, output to specific directory
mkproject myapp --type python-tool --no-git --out /tmp
```

## Output

```
Scaffolding myapp (python-tool)

  created myapp/myapp.py
  created myapp/requirements.txt
  created myapp/README.md
  created myapp/LICENSE
  created myapp/.gitignore
  created myapp/.github/workflows/ci.yml

Initializing git...
  git init + initial commit

Done! Project created at /path/to/myapp

Next steps:
  cd myapp
  python3 -m venv .venv && source .venv/bin/activate
  pip install -r requirements.txt
```

## Options

| Flag | Default | Description |
|------|---------|-------------|
| `--type`, `-t` | — | Project type (required): `python-tool`, `terraform-module`, `docker-stack` |
| `--description`, `-d` | — | One-line project description |
| `--author` | git user.name | Author name for LICENSE |
| `--no-git` | false | Skip git init and initial commit |
| `--github` | false | Create GitHub repo and push (`GITHUB_TOKEN` required) |
| `--private` | false | Make GitHub repo private |
| `--out` | `.` | Parent directory for the new project |

## License

MIT
