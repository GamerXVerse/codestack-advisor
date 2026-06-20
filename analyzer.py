import os
import json

from utils.file_reader import read_file_safe, read_file_lines_safe, is_text_file
from utils.filters import should_ignore_directory, should_ignore_file, get_language_from_extension, get_extension_counts

INDICATOR_FILES = {
    "requirements.txt": "python",
    "setup.py": "python",
    "setup.cfg": "python",
    "pyproject.toml": "python",
    "Pipfile": "python",
    "package.json": "javascript",
    "tsconfig.json": "typescript",
    "next.config.js": "nextjs",
    "Cargo.toml": "rust",
    "go.mod": "go",
    "go.sum": "go",
    "Gemfile": "ruby",
    "Rakefile": "ruby",
    "pom.xml": "java",
    "build.gradle": "java",
    "build.gradle.kts": "java",
    "Dockerfile": "docker",
    "docker-compose.yml": "docker",
    "Makefile": "make",
    "CMakeLists.txt": "cmake",
}

ML_LIBRARIES = {
    "sklearn": "scikit-learn",
    "scikit-learn": "scikit-learn",
    "scikitlearn": "scikit-learn",
    "tensorflow": "tensorflow",
    "torch": "pytorch",
    "pytorch": "pytorch",
    "keras": "tensorflow",
    "xgboost": "xgboost",
    "lightgbm": "lightgbm",
    "catboost": "catboost",
    "transformers": "huggingface",
    "huggingface": "huggingface",
    "pandas": "pandas",
    "numpy": "numpy",
    "statsmodels": "statsmodels",
    "prophet": "prophet",
    "pmdarima": "pmdarima",
    "optuna": "optuna",
    "shap": "shap",
    "mlflow": "mlflow",
    "fastai": "fastai",
    "jax": "jax",
}

WEB_FRAMEWORKS = {
    "flask": "flask",
    "fastapi": "fastapi",
    "django": "django",
    "aiohttp": "aiohttp",
    "sanic": "sanic",
    "starlette": "starlette",
    "express": "express",
    "koa": "koa",
    "next": "nextjs",
    "nuxt": "nuxtjs",
    "react": "react",
    "vue": "vue",
    "angular": "angular",
    "svelte": "svelte",
}

DOMAIN_SIGNALS = {
    "classification": [
        "classifier", "classification", "classify",
        "LogisticRegression", "RandomForestClassifier", "SVC", "SVM",
        "KNeighborsClassifier", "DecisionTreeClassifier", "GradientBoostingClassifier",
    ],
    "regression": [
        "regression", "regressor", "LinearRegression", "Ridge", "Lasso",
        "ElasticNet", "RandomForestRegressor", "GradientBoostingRegressor",
        "SVR", "KNeighborsRegressor",
    ],
    "clustering": [
        "clustering", "cluster", "KMeans", "DBSCAN", "HDBSCAN",
        "AgglomerativeClustering", "GaussianMixture",
    ],
    "time-series": [
        "time series", "timeseries", "forecast", "forecasting",
        "ARIMA", "SARIMA", "SARIMAX", "Prophet", "seasonal", "trend",
        "datetime", "timestamp", "rolling", "lag",
    ],
    "nlp": [
        "nlp", "natural language", "text processing", "tokenize", "tokenizer",
        "transformer", "bert", "gpt", "llm", "language model",
        "TextBlob", "spacy", "nltk", "Word2Vec", "GloVe",
        "LangChain", "LlamaIndex", "RAG", "embedding", "vector",
    ],
    "computer-vision": [
        "computer vision", "image", "cv2", "opencv", "convolutional",
        "CNN", "ResNet", "YOLO", "object detection", "segmentation",
        "PIL", "Image", "torchvision",
    ],
    "deep-learning": [
        "deep learning", "neural network", "DNN", "CNN", "RNN", "LSTM",
        "GRU", "transformer", "attention", "dropout", "batch norm",
        "activation", "relu", "softmax", "backprop",
    ],
    "data-engineering": [
        "etl", "data pipeline", "spark", "pyspark", "dask",
        "airflow", "prefect", "dagster", "kafka", "streaming",
        "data warehouse", "data lake",
    ],
}


def analyze_codebase(repo_path):
    repo_path = os.path.abspath(repo_path)
    if not os.path.isdir(repo_path):
        raise ValueError(f"Path does not exist or is not a directory: {repo_path}")

    indicator_files_found = _find_indicator_files(repo_path)
    all_file_paths = _walk_repo(repo_path)
    extension_counts = get_extension_counts(all_file_paths)
    primary_language = _determine_primary_language(extension_counts)
    stack = _detect_stack(indicator_files_found, extension_counts)
    libraries = _detect_libraries(all_file_paths)
    project_type = _detect_project_type(stack, libraries, all_file_paths)
    domain_signals = _detect_domain_signals(all_file_paths)

    summary = {
        "repo_path": repo_path,
        "total_files_analyzed": len(all_file_paths),
        "indicator_files": indicator_files_found,
        "extension_counts": extension_counts,
        "primary_language": primary_language,
        "stack": stack,
        "libraries_detected": libraries,
        "project_type": project_type,
        "domain_signals": domain_signals,
    }

    return summary


def _find_indicator_files(repo_path):
    found = {}
    for fname, label in INDICATOR_FILES.items():
        full_path = os.path.join(repo_path, fname)
        if os.path.isfile(full_path):
            found[fname] = label
    pyproject = os.path.join(repo_path, "pyproject.toml")
    if os.path.isfile(pyproject):
        content = read_file_safe(pyproject)
        if content and "setuptools" not in content.lower() and "poetry" not in content.lower():
            found.setdefault("pyproject.toml", "python")
    return found


def _walk_repo(repo_path):
    file_paths = []
    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if not should_ignore_directory(d)]
        for fname in files:
            if should_ignore_file(fname):
                continue
            full_path = os.path.join(root, fname)
            if is_text_file(full_path):
                file_paths.append(full_path)
    return file_paths


def _determine_primary_language(extension_counts):
    if not extension_counts:
        return "unknown"
    return max(extension_counts, key=extension_counts.get)


def _detect_stack(indicator_files, extension_counts):
    stack = set()
    for value in indicator_files.values():
        if value not in ("docker", "make", "cmake"):
            stack.add(value)
    if not stack:
        top_languages = sorted(extension_counts, key=extension_counts.get, reverse=True)[:3]
        stack.update(top_languages)
    return sorted(stack)


def _detect_libraries(file_paths):
    found = set()
    for fp in file_paths:
        if not fp.endswith(".py"):
            continue
        lines = read_file_lines_safe(fp)
        if not lines:
            continue
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("import ") or stripped.startswith("from "):
                for lib_key, lib_name in ML_LIBRARIES.items():
                    if lib_key in stripped.lower():
                        found.add(lib_name)
                for fw_key, fw_name in WEB_FRAMEWORKS.items():
                    if fw_key in stripped.lower():
                        found.add(fw_name)
    return sorted(found)


def _detect_project_type(stack, libraries, file_paths):
    types = set()

    ml_libs = set(ML_LIBRARIES.values())
    if any(lib in ml_libs for lib in libraries):
        types.add("ml")
    if any(lib in libraries for lib in ["pandas", "numpy", "scikit-learn"]):
        types.add("data-science")

    web_fws = set(WEB_FRAMEWORKS.values())
    if any(lib in web_fws for lib in libraries):
        types.add("web-app")
    if any(lib in libraries for lib in ["fastapi", "flask", "django", "express", "starlette"]):
        types.add("api")

    for fp in file_paths:
        if not fp.endswith(".py"):
            continue
        lines = read_file_lines_safe(fp)
        if not lines:
            continue
        for line in lines:
            stripped = line.strip()
            if "argparse" in stripped or "click" in stripped or "typer" in stripped:
                types.add("cli")
                break
            if "@app.route" in stripped or "@app.get" in stripped or "@app.post" in stripped:
                types.add("api")
        if len(types) >= 4:
            break

    if not types:
        types.add("general")

    return sorted(types)


def _detect_domain_signals(file_paths):
    signals = {}
    for fp in file_paths:
        if not fp.endswith((".py", ".ipynb")):
            continue
        content = read_file_safe(fp)
        if not content:
            continue
        content_lower = content.lower()
        for domain, keywords in DOMAIN_SIGNALS.items():
            for kw in keywords:
                if kw.lower() in content_lower:
                    signals[domain] = signals.get(domain, 0) + 1
    sorted_signals = sorted(signals.items(), key=lambda x: x[1], reverse=True)
    return {k: v for k, v in sorted_signals}
