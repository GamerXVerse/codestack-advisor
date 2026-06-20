KEYWORD_MAP = {
    "cost_sensitive": [
        "cost", "cheap", "free", "budget", "affordable", "inexpensive",
        "low-cost", "reduce cost", "save money", "cheaper",
    ],
    "debuggable": [
        "debug", "debuggable", "debugging", "troubleshoot", "diagnose",
        "logging", "log", "trace", "inspect", "observability",
        "understand", "explainable", "interpretable", "transparent",
    ],
    "production_ready": [
        "production", "deploy", "deployment", "prod", "production-ready",
        "stable", "reliable", "robust", "enterprise", "productionize",
        "make production ready", "production grade", "go live",
    ],
    "accuracy": [
        "accuracy", "accurate", "precision", "better results", "improve accuracy",
        "performance", "better predictions", "more accurate",
    ],
    "speed": [
        "speed", "fast", "faster", "performance", "slow", "latency",
        "throughput", "efficient", "optimize", "reduce time", "quick",
        "real-time", "realtime",
    ],
    "scalability": [
        "scale", "scalability", "scalable", "grow", "handle more",
        "big data", "large scale", "high volume", "distributed",
    ],
    "reduce_cost": [
        "reduce cost", "lower cost", "cost reduction", "cheaper",
        "save money", "cost optimization",
    ],
    "simplicity": [
        "simple", "easy", "straightforward", "minimal", "lightweight",
        "clean", "less complex",
    ],
}

DOMAIN_KEYWORDS = {
    "classification": ["classification", "classify", "classifier", "categorize"],
    "regression": ["regression", "predict continuous", "forecast numeric"],
    "clustering": ["clustering", "cluster", "segment", "group"],
    "time-series": ["time series", "timeseries", "temporal", "forecast", "forecasting", "trend"],
    "nlp": ["nlp", "natural language", "text", "language model", "llm", "transformer", "bert", "gpt", "rag"],
    "computer-vision": ["computer vision", "image", "vision", "object detection", "cnn", "convolutional"],
    "deep-learning": ["deep learning", "neural network", "dnn", "cnn", "rnn", "lstm", "transformer"],
    "anomaly-detection": ["anomaly", "outlier", "anomaly detection", "fraud"],
    "recommendation": ["recommendation", "recommender", "recommend", "collaborative filtering"],
    "deployment": ["deploy", "deployment", "serve", "serving", "productionize"],
    "monitoring": ["monitor", "monitoring", "observability", "alert", "dashboard"],
    "etl": ["etl", "pipeline", "data pipeline", "extract", "transform", "load"],
    "testing": ["test", "testing", "unit test", "integration test", "quality"],
}


def parse_intent(goal):
    if not goal:
        return {
            "raw_goal": "",
            "cost_sensitive": False,
            "debuggable": False,
            "production_ready": False,
            "focus": [],
            "domains": [],
        }

    goal_lower = goal.lower()

    result = {
        "raw_goal": goal,
        "cost_sensitive": _check_keywords(goal_lower, KEYWORD_MAP["cost_sensitive"]),
        "debuggable": _check_keywords(goal_lower, KEYWORD_MAP["debuggable"]),
        "production_ready": _check_keywords(goal_lower, KEYWORD_MAP["production_ready"]),
        "focus": [],
        "domains": [],
    }

    focus_map = {
        "accuracy": "accuracy",
        "speed": "speed",
        "scalability": "scalability",
        "reduce_cost": "reduce_cost",
        "simplicity": "simplicity",
    }
    for key, label in focus_map.items():
        if _check_keywords(goal_lower, KEYWORD_MAP[key]):
            result["focus"].append(label)

    for domain, keywords in DOMAIN_KEYWORDS.items():
        if _check_keywords(goal_lower, keywords):
            result["domains"].append(domain)

    if "production-ready" in result.get("focus", []):
        result["production_ready"] = True

    return result


def _check_keywords(text, keywords):
    for kw in keywords:
        if kw in text:
            return True
    return False
