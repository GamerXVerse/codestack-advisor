import os

MAX_FILE_SIZE_BYTES = 1_000_000
TEXT_EXTENSIONS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".go", ".rs", ".rb",
    ".c", ".cpp", ".h", ".hpp", ".cs", ".swift", ".kt", ".kts",
    ".json", ".yaml", ".yml", ".toml", ".xml", ".csv", ".tsv",
    ".md", ".txt", ".rst", ".cfg", ".ini", ".env", ".properties",
    ".html", ".css", ".scss", ".less", ".sass",
    ".sh", ".bash", ".zsh", ".fish", ".ps1", ".bat",
    ".sql", ".graphql", ".proto",
    ".dockerfile", ".makefile", ".cmake", ".gradle",
    ".conf", ".lock", ".gitignore", ".editorconfig",
}

BINARY_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".svg",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".zip", ".tar", ".gz", ".bz2", ".7z", ".rar",
    ".exe", ".dll", ".so", ".dylib", ".bin",
    ".mp3", ".mp4", ".avi", ".mov", ".wav",
    ".pyc", ".pyo", ".class", ".o", ".obj",
    ".ttf", ".otf", ".woff", ".woff2", ".eot",
    ".db", ".sqlite", ".sqlite3",
}


def is_text_file(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    basename = os.path.basename(file_path).lower()

    if ext in BINARY_EXTENSIONS:
        return False
    if ext in TEXT_EXTENSIONS:
        return True

    if basename in {"dockerfile", "makefile", "license", "changelog"}:
        return True

    if basename.startswith("."):
        return True

    try:
        with open(file_path, "rb") as f:
            chunk = f.read(1024)
        try:
            chunk.decode("utf-8")
            return True
        except UnicodeDecodeError:
            return False
    except (OSError, IOError):
        return False


def read_file_safe(file_path):
    if not os.path.isfile(file_path):
        return None
    if os.path.getsize(file_path) > MAX_FILE_SIZE_BYTES:
        return None
    if not is_text_file(file_path):
        return None

    encodings = ["utf-8", "latin-1", "cp1252"]
    for enc in encodings:
        try:
            with open(file_path, "r", encoding=enc) as f:
                return clean_text(f.read())
        except (UnicodeDecodeError, OSError):
            continue
    return None


def read_file_lines_safe(file_path):
    if not os.path.isfile(file_path):
        return None
    if os.path.getsize(file_path) > MAX_FILE_SIZE_BYTES:
        return None
    if not is_text_file(file_path):
        return None

    encodings = ["utf-8", "latin-1", "cp1252"]
    for enc in encodings:
        try:
            with open(file_path, "r", encoding=enc) as f:
                return [clean_text(line) for line in f]
        except (UnicodeDecodeError, OSError):
            continue
    return None


def clean_text(text):
    try:
        text.encode("ascii")
        return text
    except UnicodeEncodeError:
        return text.encode("ascii", errors="ignore").decode("ascii")
