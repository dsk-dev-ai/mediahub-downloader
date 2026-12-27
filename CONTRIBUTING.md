# Contributing to MediaHub Downloader

First off, thank you for considering contributing to MediaHub Downloader! It's people like you who make this project great. 🎉

We welcome contributions of all kinds — not just code. Documentation, bug reports, feature suggestions, UI/UX improvements, translations, and testing are all incredibly valuable.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How to Contribute](#how-to-contribute)
  - [Report a Bug](#report-a-bug)
  - [Suggest a Feature](#suggest-a-feature)
  - [Improve Documentation](#improve-documentation)
  - [Submit a Pull Request](#submit-a-pull-request)
- [Development Setup](#development-setup)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Commit Message Conventions](#commit-message-conventions)
- [Pull Request Process](#pull-request-process)
- [Getting Help](#getting-help)

## Code of Conduct

This project adheres to a [Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code. Please report unacceptable behavior to the project maintainers.

## Getting Started

1. **Fork** the repository on GitHub
2. **Clone** your fork locally:
   ```bash
   git clone https://github.com/your-username/mediahub-downloader.git
   cd mediahub-downloader
   ```
3. **Create a branch** for your work:
   ```bash
   git checkout -b fix/issue-description
   # or
   git checkout -b feat/feature-description
   ```
4. **Set up the development environment** (see [Development Setup](#development-setup))
5. **Make your changes** following the [Coding Standards](#coding-standards)
6. **Test your changes** (see [Testing](#testing))
7. **Commit and push** following [Commit Message Conventions](#commit-message-conventions)
8. **Open a Pull Request** (see [Pull Request Process](#pull-request-process))

## How to Contribute

### Report a Bug

If you find a bug, please [open an issue](https://github.com/dsk-dev-ai/mediahub-downloader/issues/new?template=bug_report.md) with:

- **Title**: Clear and descriptive
- **Description**: What happened vs. what you expected
- **Steps to reproduce**: Detailed steps to reproduce the issue
- **Environment**: OS, Python version, app version
- **Screenshots**: If applicable
- **Logs**: Error messages or log output

### Suggest a Feature

Feature suggestions are welcome! [Open an issue](https://github.com/dsk-dev-ai/mediahub-downloader/issues/new?template=feature_request.md) with:

- **Title**: Clear and descriptive
- **Problem**: What problem does this feature solve?
- **Solution**: Describe the feature you'd like
- **Alternatives**: Any alternatives you've considered
- **Mockups**: UI mockups if applicable

### Improve Documentation

Good documentation is crucial. You can help by:

- Fixing typos or unclear wording
- Adding examples or tutorials
- Translating documentation to other languages
- Improving docstrings in the code

Documentation files are in the project root (`README.md`, `CONTRIBUTING.md`) and the `docs/` directory.

### Submit a Pull Request

1. Ensure your PR addresses a specific issue (create one first if needed)
2. Follow the [Pull Request Process](#pull-request-process)
3. Be responsive to feedback during code review

## Development Setup

### Prerequisites

- **Python 3.9** or higher
- **Git**
- **FFmpeg** (optional — the app can auto-download it)
- **Make** (optional, for Makefile targets)

### Step-by-step Setup

```bash
# 1. Fork and clone the repository
git clone https://github.com/your-username/mediahub-downloader.git
cd mediahub-downloader

# 2. Create a virtual environment
python -m venv .venv

# 3. Activate it
# Linux/macOS:
source .venv/bin/activate
# Windows:
# .venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Install development dependencies
pip install -r requirements-dev.txt

# 6. Install pre-commit hooks (optional but recommended)
pre-commit install
```

### Verify Your Setup

```bash
# Run the app
python main.py

# Run tests
pytest tests/ -v

# Run linters
flake8 mediahub/ tests/ main.py
```

## Coding Standards

We use a strict set of tools to maintain code quality. All code must pass these checks.

### Code Formatting

We use **Black** for code formatting:

```bash
# Format all code
black mediahub/ tests/ main.py

# Check if code is formatted (doesn't modify files)
black --check mediahub/ tests/ main.py
```

Black is opinionated and non-negotiable. It ensures consistent formatting across all contributions.

### Import Sorting

We use **isort** to sort imports consistently:

```bash
isort mediahub/ tests/ main.py
```

### Linting

We use **Flake8** for linting:

```bash
flake8 mediahub/ tests/ main.py
```

Plugins we use:
- `flake8-bugbear` — finds likely bugs
- `flake8-comprehensions` — suggests better list/dict comprehension patterns
- `flake8-docstrings` — ensures proper docstrings (optional for now)

### Type Checking

We use **mypy** for static type checking:

```bash
mypy mediahub/ main.py
```

All new code should include type annotations. Running mypy should not produce any errors.

### Pre-commit Hooks

We provide a `.pre-commit-config.yaml` that runs all checks automatically before each commit:

```bash
pre-commit run --all-files
```

If you've installed pre-commit hooks, these checks run automatically on `git commit`.

### Python Style Guidelines

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) (enforced by Black and Flake8)
- Use type hints for all function signatures and class attributes
- Write docstrings for all public modules, classes, and functions (Google style preferred)
- Keep functions small and focused — single responsibility principle
- Use descriptive variable names
- Prefer explicit over implicit (Zen of Python)
- Use f-strings for string formatting
- Use pathlib for file path operations
- Use context managers (`with` statements) for resource management

### Naming Conventions

| Element | Convention | Example |
|---|---|---|
| Modules | `snake_case` | `downloader.py` |
| Classes | `PascalCase` | `DownloadManager` |
| Functions | `snake_case` | `download_video()` |
| Variables | `snake_case` | `download_path` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_CONCURRENT_DOWNLOADS` |
| Private members | `_prefix` | `_internal_method()` |
| Protected members | `_prefix` | `_protected_attr` |

## Testing

We use **pytest** for testing with coverage tracking.

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=mediahub -v

# Run with HTML coverage report
pytest tests/ --cov=mediahub --cov-report=html

# Run specific test file
pytest tests/test_downloader.py

# Run tests matching a keyword
pytest -k "queue"
```

### Writing Tests

- All tests go in the `tests/` directory
- Test files should follow the pattern `test_<module>.py`
- Use descriptive test function names (`test_download_video_success`)
- Mock external services (yt-dlp, network, file system) using `unittest.mock`
- Cover edge cases (empty URLs, invalid formats, network errors)
- Aim for at least 80% code coverage for new code
- Use pytest fixtures for reusable test setup

### Test Structure Example

```python
# tests/test_downloader.py
from unittest.mock import patch, MagicMock
import pytest

from mediahub.core.downloader import Downloader


@pytest.fixture
def downloader():
    return Downloader()


def test_download_video_success(downloader):
    with patch("mediahub.core.downloader.yt_dlp") as mock_ytdlp:
        mock_ytdlp.YoutubeDL.return_value.extract_info.return_value = {
            "title": "Test Video",
            "url": "https://youtube.com/watch?v=test",
        }
        result = downloader.download("https://youtube.com/watch?v=test")
        assert result["title"] == "Test Video"
```

## Commit Message Conventions

We follow [Conventional Commits](https://www.conventionalcommits.org/) for commit messages:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

### Types

| Type | Usage |
|---|---|
| `feat` | A new feature |
| `fix` | A bug fix |
| `docs` | Documentation changes |
| `style` | Code style changes (formatting, no code change) |
| `refactor` | Code refactoring (no functional change) |
| `perf` | Performance improvements |
| `test` | Adding or updating tests |
| `chore` | Build, dependencies, CI, etc. |
| `ci` | CI/CD changes |
| `i18n` | Internationalization / translations |

### Examples

```
feat(downloader): add format selector for audio quality
fix(queue): resolve crash when resuming completed download
docs(readme): update installation instructions for Windows
style(core): format code with black
refactor(ui): extract download card into separate widget
test(downloader): add tests for URL validation
chore(deps): update yt-dlp to 2024.12.0
ci: add GitHub Actions workflow for Linux builds
```

### Rules

- Limit the subject line to **72 characters**
- Use the **imperative mood** ("add" not "added" or "adds")
- Don't capitalize the first letter of the subject
- Don't use a period at the end of the subject line
- Use the body to explain what and why (not how)
- Reference issues and PRs in the footer

## Pull Request Process

1. **Create a branch** from `main` with a descriptive name:
   - `fix/description-of-bug`
   - `feat/description-of-feature`
   - `docs/description-of-change`

2. **Make your changes** following the coding standards above

3. **Run all checks locally**:
   ```bash
   # Format and lint
   black mediahub/ tests/ main.py
   isort mediahub/ tests/ main.py
   flake8 mediahub/ tests/ main.py
   mypy mediahub/ main.py

   # Test
   pytest tests/ --cov=mediahub -v
   ```

4. **Commit** using conventional commit format

5. **Push to your fork**:
   ```bash
   git push origin your-branch-name
   ```

6. **Open a Pull Request** on GitHub:
   - Use a clear title matching the conventional commit format
   - Reference the issue number in the description (`Closes #123`)
   - Describe what your PR does and why
   - Add screenshots for UI changes
   - Check that all CI checks pass

7. **Code Review**:
   - A maintainer will review your PR
   - Address any feedback or requested changes
   - Be patient — we're all volunteers!

8. **Merge**:
   - Once approved, a maintainer will merge your PR
   - Celebrate! 🎉

### PR Checklist

Before submitting, make sure:

- [ ] Code follows the coding standards (Black, isort, Flake8, mypy)
- [ ] All tests pass
- [ ] New code includes tests
- [ ] Documentation is updated (if needed)
- [ ] Commit messages follow conventional commits
- [ ] Branch is up to date with `main`
- [ ] PR description clearly describes the change

## Getting Help

If you need help at any point:

- **Open a Discussion**: Use [GitHub Discussions](https://github.com/dsk-dev-ai/mediahub-downloader/discussions) for questions and general inquiries
- **Open an Issue**: For bug reports and feature requests
- **Read the Docs**: Check the `docs/` directory for developer documentation
- **Join the Community**: Links to community chat will be added soon

### For New Contributors

If this is your first open source contribution, welcome! Here are some good starting points:

- Look for issues labeled [`good first issue`](https://github.com/dsk-dev-ai/mediahub-downloader/labels/good%20first%20issue)
- Look for issues labeled [`help wanted`](https://github.com/dsk-dev-ai/mediahub-downloader/labels/help%20wanted)
- Improve documentation (typos, clarity, examples)
- Add more tests

Don't hesitate to ask questions — we're here to help!

---

## Thank You

Every contribution, no matter how small, makes this project better. Thank you for being part of the MediaHub Downloader community! 🚀

---

<details>
<summary><b>Quick Reference Card</b></summary>

```bash
# Setup
git clone https://github.com/your-username/mediahub-downloader.git
cd mediahub-downloader
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Daily workflow
git checkout -b feat/my-feature
# ... make changes ...
black mediahub/ tests/ main.py
isort mediahub/ tests/ main.py
flake8 mediahub/ tests/ main.py
mypy mediahub/ main.py
pytest tests/ --cov=mediahub -v
git add -A
git commit -m "feat: add my awesome feature"
git push origin feat/my-feature
# Open PR on GitHub
```

</details>
