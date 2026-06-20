from tools_db import get_all_tools


def rank_tools(codebase_summary, intent_metrics):
    tools = get_all_tools()
    ranked = []

    stack = set(codebase_summary.get("stack", []))
    project_types = set(codebase_summary.get("project_type", []))
    domain_signals = set(codebase_summary.get("domain_signals", {}).keys())
    intent_domains = set(intent_metrics.get("domains", []))

    all_domains = domain_signals | intent_domains

    for tool in tools:
        score = 0.0
        reasons = []

        compat_stacks = set(tool.get("compatible_stacks", []))
        tool_project_types = set(tool.get("project_types", []))
        tool_domains = set(tool.get("domains", []))

        stack_overlap = len(stack & compat_stacks)
        if stack_overlap > 0:
            stack_score = min(stack_overlap * 40, 40)
            score += stack_score
            reasons.append(f"Stack compatibility: {stack_score:.0f}/40 (matches: {stack & compat_stacks})")
        elif "python" in compat_stacks and "python" in stack:
            score += 40
            reasons.append("Stack compatibility: 40/40 (Python-native)")

        type_overlap = len(project_types & tool_project_types)
        if type_overlap > 0:
            type_score = min(type_overlap * 30, 30)
            score += type_score
            reasons.append(f"Project type match: {type_score:.0f}/30 (matches: {project_types & tool_project_types})")
        elif "general" in project_types:
            score += 10
            reasons.append("Project type match: 10/30 (general-purpose)")

        domain_overlap = len(all_domains & tool_domains)
        if domain_overlap > 0:
            domain_score = min(domain_overlap * 20, 20)
            score += domain_score
            reasons.append(f"Domain relevance: {domain_score:.0f}/20 (matches: {all_domains & tool_domains})")

        constraint_score = 0
        if intent_metrics.get("cost_sensitive"):
            if tool["cost"] == "free":
                constraint_score += 10
                reasons.append("Constraint: +10 (free tool matches cost sensitivity)")
            elif tool["cost"] == "freemium":
                constraint_score += 5
                reasons.append("Constraint: +5 (freemium tool partially matches cost sensitivity)")
        else:
            constraint_score += 5
            reasons.append("Constraint: +5 (no cost constraint)")

        if intent_metrics.get("debuggable"):
            if tool["debuggable"]:
                constraint_score += 10
                reasons.append("Constraint: +10 (debuggable tool)")
            else:
                constraint_score -= 5
                reasons.append("Constraint: -5 (not debuggable)")
        else:
            constraint_score += 2
            reasons.append("Constraint: +2 (debuggability not required)")

        if intent_metrics.get("production_ready"):
            if tool["production_ready"]:
                constraint_score += 10
                reasons.append("Constraint: +10 (production-ready tool)")
            else:
                constraint_score -= 10
                reasons.append("Constraint: -10 (not production-ready)")
        else:
            constraint_score += 2
            reasons.append("Constraint: +2 (production readiness not required)")

        score += constraint_score

        focus_bonus = 0
        for focus_area in intent_metrics.get("focus", []):
            if _focus_matches_tool(focus_area, tool):
                focus_bonus += 5
                reasons.append(f"Focus alignment: +5 (matches '{focus_area}')")
        score += focus_bonus

        popularity_score = tool.get("popularity", 50) / 100 * 5
        score += popularity_score
        reasons.append(f"Popularity: {popularity_score:.1f}/5")

        ranked.append({
            "name": tool["name"],
            "use_case": tool["use_case"],
            "cost": tool["cost"],
            "score": round(score, 1),
            "max_score": 135,
            "reasons": reasons,
            "strengths": tool["strengths"],
        })

    ranked.sort(key=lambda x: x["score"], reverse=True)
    return ranked


def _focus_matches_tool(focus_area, tool):
    focus_to_domain = {
        "accuracy": {"classification", "regression", "deep-learning", "optimization", "hyperparameter-tuning"},
        "speed": {"performance", "optimization", "inference", "data-processing"},
        "scalability": {"scalability", "big-data", "distributed-computing", "deployment"},
        "reduce_cost": {"optimization", "inference", "data-processing"},
        "simplicity": {"prototyping", "demo", "validation", "data-processing"},
    }
    tool_domains = set(tool.get("domains", []))
    relevant = focus_to_domain.get(focus_area, set())
    return bool(tool_domains & relevant)
