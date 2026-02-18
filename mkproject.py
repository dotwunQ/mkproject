#!/usr/bin/env python3
"""
mkproject — Project scaffolder for common DevOps project types.

Creates a fully-structured project directory with all boilerplate files,
optional git init, and optional GitHub repo creation.

Usage:
    mkproject myapp --type python-tool
    mkproject mystack --type docker-stack --description "My web app stack"
    mkproject mymod --type terraform-module --author "Jane Doe"
    mkproject myapp --type python-tool --github
"""

import argparse
import json
import os
import subprocess
import sys
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path

try:
    from tabulate import tabulate
    HAS_TABULATE = True
except ImportError:
    HAS_TABULATE = False


def color(text: str, code: str) -> str:
    """Wrap text in ANSI color code if stdout is a TTY."""
    if not sys.stdout.isatty():
        return text
    return f"\033[{code}m{text}\033[0m"


def get_git_username() -> str:
    """Get git config user.name."""
    try:
        result = subprocess.run(
            ["git", "config", "user.name"],
            capture_output=True, text=True, timeout=5,
        )
        name = result.stdout.strip()
        return name if name else "Author"
    except Exception:
        return "Author"


def write_file(path: Path, content: str):
    """Write a file, creating parent dirs as needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    # Show path relative to project root (two levels up from file)
    try:
        rel = path.relative_to(path.parents[len(path.parts) - 2])
    except ValueError:
        rel = path
    print(f"  {color('created', '32')} {rel}")


MIT_LICENSE = """\
MIT License

Copyright (c) {year} {author}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


# ── python-tool ──────────────────────────────────────────────────────────────

def scaffold_python_tool(proj_dir: Path, name: str, description: str, author: str, year: int):
    """Scaffold a single-file Python CLI tool."""

    py_lines = [
        "#!/usr/bin/env python3",
        '"""',
        f"{name} \u2014 {description}",
        "",
        "Usage:",
        f"    {name} [options]",
        f"    {name} --help",
        '"""',
        "",
        "import argparse",
        "import json",
        "import sys",
        "",
        "try:",
        "    from tabulate import tabulate",
        "    HAS_TABULATE = True",
        "except ImportError:",
        "    HAS_TABULATE = False",
        "",
        "",
        "def color(text: str, code: str) -> str:",
        '    """Wrap text in ANSI color code if stdout is a TTY."""',
        "    if not sys.stdout.isatty():",
        "        return text",
        r'    return f"\033[{code}m{text}\033[0m"',
        "",
        "",
        "def main():",
        "    parser = argparse.ArgumentParser(",
        f'        description="{description}",',
        "        formatter_class=argparse.RawDescriptionHelpFormatter,",
        '        epilog="""',
        "Examples:",
        f"  {name} --help",
        '        """,',
        "    )",
        '    parser.add_argument("--json", action="store_true", help="Output as JSON")',
        "    # TODO: add your arguments here",
        "    args = parser.parse_args()",
        "",
        "    # TODO: implement your tool logic here",
        f'    result = {{"message": "Hello from {name}!"}}',
        "",
        "    if args.json:",
        "        print(json.dumps(result, indent=2))",
        "    else:",
        '        print(result["message"])',
        "",
        "",
        'if __name__ == "__main__":',
        "    main()",
        "",
    ]
    write_file(proj_dir / f"{name}.py", "\n".join(py_lines))

    write_file(proj_dir / "requirements.txt", "# Add dependencies here\n# tabulate>=0.9.0\n")

    readme = "\n".join([
        f"# {name}",
        "",
        description,
        "",
        "## Features",
        "",
        "- TODO: list key features",
        "",
        "## Install",
        "",
        "```bash",
        "pip install -r requirements.txt",
        "```",
        "",
        "Or with pipx:",
        "",
        "```bash",
        "pipx install .",
        "```",
        "",
        "## Usage",
        "",
        "```bash",
        f"# Basic usage",
        f"{name} --help",
        "",
        "# JSON output",
        f"{name} --json",
        "```",
        "",
        "## Output",
        "",
        "```",
        "TODO: show example output",
        "```",
        "",
        "## Options",
        "",
        "| Flag | Default | Description |",
        "|------|---------|-------------|",
        "| `--json` | \u2014 | Output as JSON |",
        "",
        "## License",
        "",
        "MIT",
        "",
    ])
    write_file(proj_dir / "README.md", readme)

    write_file(proj_dir / "LICENSE", MIT_LICENSE.format(year=year, author=author))

    write_file(proj_dir / ".gitignore", ".venv/\n__pycache__/\n*.pyc\ndist/\n*.egg-info/\n.env\n")

    ci_lines = [
        "name: CI",
        "",
        "on:",
        "  push:",
        "    branches: [main]",
        "  pull_request:",
        "    branches: [main]",
        "",
        "jobs:",
        "  lint:",
        "    runs-on: ubuntu-latest",
        "    steps:",
        "      - uses: actions/checkout@v4",
        "      - uses: actions/setup-python@v5",
        "        with:",
        '          python-version: "3.12"',
        "      - name: Install ruff",
        "        run: pip install ruff",
        "      - name: Lint",
        f"        run: ruff check {name}.py",
        "      - name: Syntax check",
        f"        run: python -m py_compile {name}.py",
        "",
    ]
    write_file(proj_dir / ".github" / "workflows" / "ci.yml", "\n".join(ci_lines))


# ── terraform-module ─────────────────────────────────────────────────────────

def scaffold_terraform_module(proj_dir: Path, name: str, description: str, author: str, year: int):
    """Scaffold a Terraform module directory."""

    write_file(proj_dir / "versions.tf", (
        "terraform {\n"
        "  required_version = \">= 1.5\"\n"
        "\n"
        "  # backend \"s3\" {}  # Uncomment and configure for remote state\n"
        "}\n"
    ))

    write_file(proj_dir / "variables.tf", (
        "variable \"name\" {\n"
        "  description = \"Name prefix for resources\"\n"
        "  type        = string\n"
        "}\n"
    ))

    write_file(proj_dir / "outputs.tf", (
        "# outputs.tf \u2014 define module outputs here\n"
        "\n"
        "# output \"example\" {\n"
        "#   description = \"Example output\"\n"
        "#   value       = some_resource.main.id\n"
        "# }\n"
    ))

    write_file(proj_dir / "main.tf", f"# {name} \u2014 {description}\n# TODO: Add your resources here\n")

    readme_lines = [
        f"# {name}",
        "",
        description,
        "",
        "## Requirements",
        "",
        "| Name | Version |",
        "|------|---------|",
        "| terraform | >= 1.5 |",
        "",
        "## Inputs",
        "",
        "| Name | Description | Type | Default | Required |",
        "|------|-------------|------|---------|----------|",
        "| name | Name prefix for resources | string | \u2014 | yes |",
        "",
        "## Outputs",
        "",
        "| Name | Description |",
        "|------|-------------|",
        "| <!-- TODO: document outputs --> | |",
        "",
        "## Usage",
        "",
        "```hcl",
        f'module "{name}" {{',
        f'  source = "./{name}"',
        f'  name   = "my-{name}"',
        "}",
        "```",
        "",
        "## License",
        "",
        "MIT",
        "",
    ]
    write_file(proj_dir / "README.md", "\n".join(readme_lines))

    write_file(proj_dir / "LICENSE", MIT_LICENSE.format(year=year, author=author))

    write_file(proj_dir / ".gitignore", (
        ".terraform/\n"
        "*.tfstate\n"
        "*.tfstate.*\n"
        ".terraform.lock.hcl\n"
        "*.tfvars\n"
        "!example.tfvars\n"
        "crash.log\n"
    ))

    write_file(proj_dir / "examples" / "basic" / "main.tf", (
        f"# Example: basic usage of the {name} module\n"
        "\n"
        f'module "{name}" {{\n'
        "  source = \"../../\"\n"
        f'  name   = "my-{name}"\n'
        "}\n"
    ))

    write_file(proj_dir / "examples" / "basic" / "outputs.tf", (
        f"# output \"example\" {{\n"
        f"#   value = module.{name}.example\n"
        "# }\n"
    ))


# ── docker-stack ─────────────────────────────────────────────────────────────

def scaffold_docker_stack(proj_dir: Path, name: str, description: str, author: str, year: int):
    """Scaffold a Docker Compose stack."""

    compose_lines = [
        f"# {name} \u2014 {description}",
        "",
        'version: "3.9"',
        "",
        "services:",
        "  app:",
        "    image: # TODO: set image",
        f"    container_name: {name}-app",
        "    restart: unless-stopped",
        "    env_file: .env",
        "    ports:",
        "      - \"${APP_PORT:-8080}:8080\"",
        "    networks:",
        f"      - {name}-net",
        "    volumes:",
        f"      - {name}-data:/data",
        "    # healthcheck:",
        "#   test: [\"CMD\", \"curl\", \"-f\", \"http://localhost:8080/health\"]",
        "#   interval: 30s",
        "#   timeout: 10s",
        "#   retries: 3",
        "",
        "networks:",
        f"  {name}-net:",
        "    driver: bridge",
        "",
        "volumes:",
        f"  {name}-data:",
        "",
    ]
    write_file(proj_dir / "docker-compose.yml", "\n".join(compose_lines))

    env_lines = [
        f"# {name} environment variables",
        "# Copy to .env and fill in values",
        "",
        "# App configuration",
        "APP_PORT=8080",
        "",
        "# TODO: add service-specific variables",
        "# DATABASE_URL=postgres://user:pass@db:5432/mydb",
        "# SECRET_KEY=changeme",
        "",
    ]
    write_file(proj_dir / ".env.example", "\n".join(env_lines))

    readme_lines = [
        f"# {name}",
        "",
        description,
        "",
        "## Prerequisites",
        "",
        "- Docker >= 24.0",
        "- Docker Compose >= 2.0",
        "",
        "## Quick Start",
        "",
        "```bash",
        "# Copy and configure environment",
        "cp .env.example .env",
        "$EDITOR .env",
        "",
        "# Start the stack",
        "make up",
        "",
        "# View logs",
        "make logs",
        "```",
        "",
        "## Configuration",
        "",
        "| Variable | Default | Description |",
        "|----------|---------|-------------|",
        "| `APP_PORT` | `8080` | Port to expose the application on |",
        "",
        "## Makefile Targets",
        "",
        "| Target | Description |",
        "|--------|-------------|",
        "| `make up` | Start all services in background |",
        "| `make down` | Stop and remove containers |",
        "| `make restart` | Restart all services |",
        "| `make logs` | Follow all service logs |",
        "| `make pull` | Pull latest images |",
        "| `make clean` | Stop services and remove volumes |",
        "",
        "## License",
        "",
        "MIT",
        "",
    ]
    write_file(proj_dir / "README.md", "\n".join(readme_lines))

    write_file(proj_dir / "LICENSE", MIT_LICENSE.format(year=year, author=author))

    write_file(proj_dir / ".gitignore", ".env\ndata/\nlogs/\n*.log\n")

    makefile_lines = [
        ".PHONY: up down restart logs pull clean",
        "",
        "up:",
        "\tdocker compose up -d",
        "",
        "down:",
        "\tdocker compose down",
        "",
        "restart:",
        "\tdocker compose restart",
        "",
        "logs:",
        "\tdocker compose logs -f",
        "",
        "pull:",
        "\tdocker compose pull",
        "",
        "clean:",
        "\tdocker compose down -v",
        "",
    ]
    write_file(proj_dir / "Makefile", "\n".join(makefile_lines))


# ── main ─────────────────────────────────────────────────────────────────────

SCAFFOLD_TYPES = {
    "python-tool": scaffold_python_tool,
    "terraform-module": scaffold_terraform_module,
    "docker-stack": scaffold_docker_stack,
}


def create_github_repo(name: str, description: str, private: bool, token: str) -> str:
    """Create a GitHub repo via API. Returns the SSH clone URL."""
    payload = json.dumps({
        "name": name,
        "description": description,
        "private": private,
        "auto_init": False,
    }).encode()

    req = urllib.request.Request(
        "https://api.github.com/user/repos",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read())
            return data["ssh_url"]
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print(f"{color('GitHub API error:', '31')} {e.code} {body}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Project scaffolder for common DevOps project types",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  mkproject myapp --type python-tool
  mkproject myapp --type python-tool --description "My CLI tool" --github
  mkproject mystack --type docker-stack --description "My web app"
  mkproject mymod --type terraform-module --author "Jane Doe" --out /tmp
        """,
    )
    parser.add_argument("name", help="Project name")
    parser.add_argument(
        "--type", "-t", required=True, choices=list(SCAFFOLD_TYPES.keys()), metavar="TYPE",
        help=f"Project type: {', '.join(SCAFFOLD_TYPES.keys())}",
    )
    parser.add_argument("--description", "-d", default="", help="One-line project description")
    parser.add_argument("--author", default=None, help="Author name for LICENSE (default: git config user.name)")
    parser.add_argument("--no-git", action="store_true", help="Skip git init and initial commit")
    parser.add_argument("--github", action="store_true",
                        help="Create GitHub repo and push (requires GITHUB_TOKEN env var)")
    parser.add_argument("--private", action="store_true", help="Make GitHub repo private")
    parser.add_argument("--out", metavar="DIR", default=None,
                        help="Parent directory (default: current directory)")
    args = parser.parse_args()

    author = args.author or get_git_username()
    year = datetime.now().year
    description = args.description or f"{args.name} project"
    out_dir = Path(args.out) if args.out else Path.cwd()
    proj_dir = out_dir / args.name

    if proj_dir.exists():
        print(f"{color('Error:', '31')} directory already exists: {proj_dir}", file=sys.stderr)
        sys.exit(1)

    print(f"\nScaffolding {color(args.name, '36')} ({color(args.type, '33')})\n")

    scaffold_fn = SCAFFOLD_TYPES[args.type]
    scaffold_fn(proj_dir, args.name, description, author, year)

    if not args.no_git:
        print(f"\n{color('Initializing git...', '90')}")
        subprocess.run(["git", "init"], cwd=proj_dir, check=True, capture_output=True)
        subprocess.run(["git", "add", "-A"], cwd=proj_dir, check=True, capture_output=True)
        subprocess.run(
            ["git", "commit", "-m", f"Initial commit: {args.name} {args.type} scaffold"],
            cwd=proj_dir, check=True, capture_output=True,
        )
        print(f"  {color('git init + initial commit', '32')}")

    if args.github:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            print(f"{color('Error:', '31')} GITHUB_TOKEN environment variable not set", file=sys.stderr)
            sys.exit(1)
        print(f"\n{color('Creating GitHub repo...', '90')}")
        ssh_url = create_github_repo(args.name, description, args.private, token)
        subprocess.run(["git", "remote", "add", "origin", ssh_url], cwd=proj_dir, check=True)
        subprocess.run(["git", "push", "-u", "origin", "main"], cwd=proj_dir, check=True)
        print(f"  {color('pushed to', '32')} {ssh_url}")

    print(f"\n{color('Done!', '32')} Project created at {color(str(proj_dir), '36')}")
    print(f"\nNext steps:")
    print(f"  cd {proj_dir}")
    if args.type == "python-tool":
        print(f"  python3 -m venv .venv && source .venv/bin/activate")
        print(f"  pip install -r requirements.txt")
    elif args.type == "docker-stack":
        print(f"  cp .env.example .env && $EDITOR .env")
        print(f"  make up")
    elif args.type == "terraform-module":
        print(f"  terraform init")


if __name__ == "__main__":
    main()
