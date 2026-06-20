import os

IGNORE_DIRECTORIES = {
    ".git", "node_modules", "__pycache__", ".venv", "venv", ".env",
    ".tox", ".eggs", "build", "dist", ".mypy_cache", ".pytest_cache",
    ".ruff_cache", ".next", ".nuxt", ".cache", "target", ".idea",
    ".vscode", ".vs", "coverage", ".nyc_output", "tmp", "temp",
    ".ipynb_checkpoints", ".serverless", ".terraform",
}

IGNORE_FILE_PATTERNS = {
    ".DS_Store", "Thumbs.db", "*.pyc", "*.pyo", "*.class",
    "*.lock", "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
    "poetry.lock", "Pipfile.lock",
}

EXTENSION_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript-react",
    ".jsx": "javascript-react",
    ".go": "go",
    ".rs": "rust",
    ".java": "java",
    ".rb": "ruby",
    ".c": "c",
    ".cpp": "c++",
    ".cs": "c#",
    ".swift": "swift",
    ".kt": "kotlin",
    ".html": "html",
    ".css": "css",
    ".scss": "scss",
    ".sql": "sql",
    ".graphql": "graphql",
    ".sh": "shell",
    ".dockerfile": "docker",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".json": "json",
    ".toml": "toml",
    ".md": "markdown",
    ".r": "r",
    ".jl": "julia",
}


def should_ignore_directory(dir_name):
    return dir_name in IGNORE_DIRECTORIES or dir_name.startswith(".")


def should_ignore_file(file_name):
    if file_name in IGNORE_FILE_PATTERNS:
        return True
    _, ext = os.path.splitext(file_name)
    if ext in {".pyc", ".pyo", ".class", ".o", ".obj", ".so", ".dylib", ".dll"}:
        return True
    return False


def get_language_from_extension(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    basename = os.path.basename(file_path).lower()
    if basename == "dockerfile":
        return "docker"
    if basename == "makefile":
        return "make"
    return EXTENSION_MAP.get(ext)


def get_extension_counts(file_paths):
    counts = {}
    for fp in file_paths:
        lang = get_language_from_extension(fp)
        if lang:
            counts[lang] = counts.get(lang, 0) + 1
    return counts
