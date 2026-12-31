---
title: Getting Started with Python
description: Getting started with Python 3.13+, development tooling, uv environments, and the repository CLI for Advent of Code.
main_img:
  name: Argand Plot
  link: /assets/images/python.png
tags: 
  - name: Python Beginner's Guide
    link: https://wiki.python.org/moin/BeginnersGuide/Download
  - name: The Python Handbook
    link: https://www.freecodecamp.org/news/the-python-handbook
  - name: The Official Python Tutorial
    link: https://docs.python.org/3/tutorial/index.html
  - name: Getting started with Python in VS Code Tutorial
    link: https://code.visualstudio.com/docs/python/python-tutorial
  - name: Git
    link: https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control
  - name: uv (Python Package Manager)
    link: https://docs.astral.sh/uv/
  - name: Virtual Environment
    link: https://docs.python.org/3/library/venv.html
  - name: Conda
    link: https://docs.conda.io/projects/conda/en/latest/user-guide/getting-started.html
---
If you're new to Python, then you'll want to start here. If you're already comfortable using Python, then feel free to dive straight into the AoC walkthroughs, using the links above.

## Why Python?

If you're a **newbie** to programming, then Python is a great language to start with. If you have **a lot of programming experience**, then guess what? Python is an amazing language to learn, and you'll love it.

Many years ago, I used to write software for a living. Back then, my preferred languages were Java and C#. These days, I don't write code in my job, though I do still need to know my way around. Now I write code as a hobby. But I can honestly say: _of all the programming languages I've ever used, Python is my favourite._

For those of you coming from a background with languages like C, C#, Java, JavaScript... You may find Python's syntax and structure a bit jarring. But trust me: once you get your head around the differences, you'll love it, just like I do.

Here are some of Python's strengths:

- It's extremely readable. Its syntax tends to be aligned to natural language.
- It's highly portable. Your Python programs will run on just about any operating system.
- It's really easy to install and use.
- It's open source: free to use, and free to distribute.
- It's extremely versatile. You can use it for console applications, web applications, automation, APIs, data science, machine learning, maths and statistics, graphs, visualisation, writing games, and so much more.
- There are a massive number of open source libraries available, to do just about any task.

## My Recommendations for Getting Started

I recommend working through the following, to get started:

1. [Install Python 3.13+](#getting-and-installing-python)
1. Get a [development environment / editor](#development-environment--editor)
1. [Get Git](#git)
1. [Learn the Python basics](#python-basics)
1. [Environments & Packages with uv](#using-uv-recommended) (replaces manual `venv` and `pip`)
1. [Explore the Repository CLI](#repository-workflow-and-cli-showcase)

## Getting and Installing Python

To execute Python programs, you need a recent Python runtime installed (**Python 3.13+** is recommended for this repository). To check what you have installed, open your terminal and run:

```bash
python --version
```

If you get a response that shows you have Python 3.13+ installed, then you're good to go. (Alternatively, [`uv`](#using-uv-recommended) can download and manage isolated Python versions for you automatically!) E.g.

![Verify Python Installation]({{'/assets/images/python-version.png' | relative_url }}){:style="width: 600px"}

If you haven't got Python installed, download the latest Python 3.13+ release from [python.org](https://www.python.org/downloads/){:target="_blank"}, or install it via `uv python install 3.13`. Take a look [here](https://wiki.python.org/moin/BeginnersGuide/Download){:target="_blank"} if you need additional guidance.

## Development Environment / Editor

You can write and run Python programs without a development environment. But it's a much better — and more effective — experience, if you have one.

A **development environment** adds a wealth of features, such as:

- The ability to conveniently organise files and folders into **projects**.
- **Syntax colouring**.
- **Linting** — flagging of problems in your code, such as syntax errors, warnings, stylistic errors, or something potentially dangerous.
- **Autocompletion** — the ability to offer likely completion of what you're typing.
- **Refactoring** — the ability to rename symbols, extract methods, etc.
- **Debugging** — the ability to step through code, show the current value of variables, stop at break points, etc.
- **Keyboard commands and shortcuts** that greatly improve productivity.
- Integration with **terminals / consoles / shells**.
- The ability to install a number of freely available **extensions and plugins**, e.g. to integrate Git, Docker, Jupyter Notebooks, enhanced visualisation of certain file types and formats, and so on.

### Visual Studio Code

My favourite development environment is **Visual Studio Code** — aka **VS Code** — which can be downloaded and installed from [here](https://code.visualstudio.com/){:target="_blank"}. (Note: VS Code is not the same as _Visual Studio_, which is a different product.)

Some benefits of VS Code:

- It is **open source and free**.
- It is **platform-agnostic**. I.e. you can run it on a wide variety of operating systems, including Windows, Linux, and macOS.
- Unlike some development environments, VS Code is a very **lightweight and fast** editor.
- It is **language-agnostic**. You can use it write much more than just Python. E.g. if you want to write HTML, JavaScript, Markdown, YAML... No problem!
- It is supported by a massive library of **free extensions and plugins**.
- Really swish **Git integration**, out of the box.
- It **looks great**.
- It is highly **configurable**.

![Visual Studio Code]({{'/assets/images/vs-code-screenshot.png' | relative_url }})

### Installing and Setting Up VS Code

Check out the following useful links:

- [Obtaining and Installing VS Code](https://code.visualstudio.com/){:target="_blank"}
- [VS Code Documentation Pages](https://code.visualstudio.com/docs){:target="_blank"}
- [VS Code Getting Started Videos](https://code.visualstudio.com/docs/getstarted/introvideos){:target="_blank"}
- [Setting Up VS Code](https://code.visualstudio.com/docs/setup/setup-overview){:target="_blank"}
- [Python in VS Code](https://code.visualstudio.com/docs/languages/python){:target="_blank"}
- [Getting started with Python in VS Code Tutorial](https://code.visualstudio.com/docs/python/python-tutorial){:target="_blank"}

### Install Useful Extensions

Now you'll want to install some extensions that will make your Python — and general development — experience better. In VS Code, click on the **Extensions** button in the left-hand sidebar and install the following:

**Core Python stack:**

- **Python (Microsoft)** (`ms-python.python`) — provides rich support for the Python language, including IntelliSense, code navigation, refactoring, and test explorer. Installing it automatically bundles **Pylance** (type checking and completions), **Python Debugger** (`debugpy`), and **Python Environments** (`vscode-python-envs`).
- **Ruff** (`charliermarsh.ruff`) — blazing-fast Rust-based linter, import sorter, and formatter in a single extension. It replaces separate `pylint`, `flake8`, `black`, and `isort` extensions and matches this repository's `make check` / `make fix` targets.
- **Jupyter** (`ms-toolsai.jupyter`) — for running Jupyter notebooks (`.ipynb`) directly inside VS Code (installed separately from the Python extension).
- **Rainbow CSV** (`mechatroner.rainbow-csv`) — colourises CSV and TSV files so tabular data is easy to scan.

**Optional / workflow extras:**

- **Even Better TOML** (`tamasfe.even-better-toml`) — syntax highlighting and validation for `pyproject.toml`.
- **GitHub Actions** (`github.vscode-github-actions`) — syntax help and workflow run status for CI pipelines.
- **Makefile Tools** (`ms-vscode.makefile-tools`) — quick access to `Makefile` targets.
- **Git Graph** (`mhutchie.git-graph`) — visual commit-history browser. *(Note: `mhutchie.git-graph` is no longer actively maintained; VS Code's built-in Source Control **Graph** view or GitLens are good maintained alternatives.)*

Note: if you've followed the [Getting started with Python in VS Code Tutorial](https://code.visualstudio.com/docs/python/python-tutorial){:target="_blank"}, this will have guided you through installing some of these extensions.

## Git

Git is an extremely popular **version control system** (VCS). A VCS provides capabilities like these:

- The ability to store and track all the changes to your code or project.
- The ability to revert your project to any point in its history. E.g. to get your code back to a previous state, before you made some catastrophic error!
- The ability to share and collaborate with others.
- The ability to obtain code from others.
- The ability to branch code, e.g. for experimenting, building new features, fixing bugs, etc.
- The ability to integrate with other tools, like bug tracking and CI/CD pipelines.

### So Why Git?

Git is an open source VCS, created by the legendary Linus Torvalds. You know... The guy that created Linux.

Git is:

- Really easy to use.
- Platform-agnostic.
- Extremely fast.
- Distributed! This means that you always have a complete copy of a project's history on your own machine! But you can (and should) make use of a centralised, cloud-based repo service, like [GitHub](https://github.com/){:target="_blank"}. In fact, all of my [AoC source code]({{ site.github.repository_url }}){:target="_blank"} is stored on **GitHub**, which is how I make it available to you.

### Installing Git

- Download and install [git](https://git-scm.com/downloads){:target="_blank"}.
- See the [Git Getting Started](https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control){:target="_blank"} documentation.
- [Git Installation Guide](https://git-scm.com/book/en/v2/Getting-Started-Installing-Git){:target="_blank"}
- [Git Initial Setup](https://git-scm.com/book/en/v2/Getting-Started-First-Time-Git-Setup){:target="_blank"}

## Python Basics

Finally, if you're completely new to Python, you might want to learn some basics before you begin with AoC. Here's a list of some decent learning material to help you get started:

- [The Python Handbook](https://www.freecodecamp.org/news/the-python-handbook/){:target="_blank"}
- [The Official Python Tutorial](https://docs.python.org/3/tutorial/index.html){:target="_blank"}
- [The w3schools Python Tutorial](https://www.w3schools.com/python/default.asp){:target="_blank"}
- [Google's Python Class](https://developers.google.com/edu/python/){:target="_blank"}

## Using uv (Recommended)

In this repository, **[`uv`](https://docs.astral.sh/uv/){:target="_blank"}** completely replaces legacy `python -m venv` creation and manual `pip install` commands:

```bash
# Hydrate the complete development environment in one step:
uv sync --dev --extra jupyter --extra legacy   # or simply: make install
```

> **Note:** `make install` installs core dependencies, dev tools, JupyterLab, and `legacy` extras (`dazbo-commons` and `colorama`) so that historical solutions from 2015–2024 remain runnable locally alongside my Template v3 code.

Once installed, commands prefixed with `uv run` execute inside `.venv/` automatically — without needing manual activation scripts:

```bash
# Run any script inside .venv/
uv run python src/AoC_2025/d01/d01.py

# Launch JupyterLab for interactive notebooks
uv run jupyter lab
```

VS Code will automatically detect `.venv/` as the default Python interpreter once created.

## Repository Workflow: `make` Shortcuts & the `aoc` CLI

Every everyday task in this repository is wrapped in a **`make`** target (powered by my `uv run aoc` CLI). Run `make help` at any time to list them all:

| Task | `make` Shortcut | Equivalent `uv run aoc` Command |
| :--- | :--- | :--- |
| **Install environment** | `make install` | `uv sync --dev --extra jupyter --extra legacy` |
| **List progress** | `make list` / `make list 2025` | `uv run aoc list` / `uv run aoc list 2025` |
| **Fetch puzzle & sample** | `make fetch 2025 1 ARGS="--write-sample"` | `uv run aoc fetch 2025 1 --write-sample` |
| **Run sample checks** | `make run 2026d01 ARGS="-s -d"` | `uv run aoc run 2026d01 -s -d` |
| **Run real input** | `make run 2026 1` | `uv run aoc run 2026 1` |
| **Scaffold new year** | `make new-year 2026` | `uv run aoc new-year 2026` |
| **Auto-fix lint & format** | `make fix` | `codespell -w`, `ruff check --fix`, `ruff format` |
| **Offline check gate** | `make check` | `codespell -s`, `ruff check`, `pyright`, `pytest` |
| **Serve docs locally** | `make docs` | `cd docs && docker compose up` |

> **Tip:** Both `make run` and `uv run aoc run` accept flexible target shorthands — `1`, `01`, `d01`, `20251`, `202501`, `2025d01`, or `2025 1`. For passing CLI flags directly (like `--json` or `--no-samples`), calling `uv run aoc ...` directly is slightly shorter than `ARGS="..."`.

For more details on how our solutions are structured, see [Project Structure](/python/project_structure) and [My Advent of Code Template v3](/python/my-aoc-template3).

## Python Virtual Environments

Under the hood, tools like `uv` still create and maintain a standard **virtual environment (`venv`)** — an isolated Python context per project so package versions never conflict across projects or with your operating system.

**Always work inside a project virtual environment rather than installing packages globally.**

If you are working on a standalone project outside this repository without `uv`, you can fall back to Python's built-in `venv` module:

```bash
# Create .venv/ (never commit .venv/ to Git)
python -m venv .venv

# Activate it
source .venv/bin/activate        # Linux / macOS
.venv\Scripts\Activate.ps1       # Windows PowerShell

# Install packages
python -m pip install some-package
```

## Using Conda

[Conda](https://docs.conda.io/projects/conda/en/latest/user-guide/getting-started.html){:target="_blank"} is an alternative environment and package manager that can also bundle non-Python system libraries (such as `ffmpeg` or `graphviz`). For this repository, `uv` with `pyproject.toml` replaces our older Conda setup, though if you prefer Conda you can still create a Python 3.13+ environment with `conda create -n aoc-env python=3.13`.
