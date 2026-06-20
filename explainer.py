def generate_explanation(codebase_summary, intent_metrics, ranked_tools):
    lines = []
    lines.append("=" * 70)
    lines.append("CODESTACK ADVISOR - EXPLANATION")
    lines.append("=" * 70)
    lines.append("")

    _explain_codebase(codebase_summary, lines)
    _explain_intent(intent_metrics, lines)
    _explain_recommendations(ranked_tools, lines)

    return "\n".join(lines)


def _explain_codebase(summary, lines):
    lines.append("--- CODEBASE ANALYSIS ---")
    stack = summary.get("stack", [])
    project_type = summary.get("project_type", [])
    libraries = summary.get("libraries_detected", [])
    domains = summary.get("domain_signals", {})

    lines.append(f"  Primary language(s): {', '.join(stack) if stack else 'unknown'}")
    lines.append(f"  Project type(s): {', '.join(project_type) if project_type else 'general'}")
    lines.append(f"  Files analyzed: {summary.get('total_files_analyzed', 0)}")

    if libraries:
        lines.append(f"  Libraries detected: {', '.join(libraries)}")

    if domains:
        top_domains = list(domains.keys())[:3]
        lines.append(f"  Top domain signals: {', '.join(top_domains)}")

    lines.append("")


def _explain_intent(intent, lines):
    lines.append("--- USER INTENT ---")
    raw = intent.get("raw_goal", "")
    if not raw:
        lines.append("  No goal specified. Showing general-purpose recommendations.")
        lines.append("")
        return

    lines.append(f"  Goal: \"{raw}\"")
    lines.append(f"  Cost-sensitive: {intent.get('cost_sensitive', False)}")
    lines.append(f"  Debuggability required: {intent.get('debuggable', False)}")
    lines.append(f"  Production-ready required: {intent.get('production_ready', False)}")

    focus = intent.get("focus", [])
    if focus:
        lines.append(f"  Focus areas: {', '.join(focus)}")
    intent_domains = intent.get("domains", [])
    if intent_domains:
        lines.append(f"  Target domains: {', '.join(intent_domains)}")
    lines.append("")


def _explain_recommendations(ranked, lines):
    lines.append("--- TOP RECOMMENDATIONS ---")
    if not ranked:
        lines.append("  No matching tools found.")
        return

    top = ranked[:5]
    for i, tool in enumerate(top, 1):
        lines.append(f"  {i}. {tool['name']} (Score: {tool['score']:.1f})")
        lines.append(f"     {tool['strengths']}")

    lines.append("")

    if len(ranked) > 1:
        top_tool = ranked[0]
        runner_up = ranked[1]
        lines.append(f"  Why {top_tool['name']} over {runner_up['name']}?")
        score_diff = top_tool["score"] - runner_up["score"]
        lines.append(f"     Score difference: {score_diff:.1f} points.")
        top_reasons = set(top_tool.get("reasons", []))
        runner_reasons = set(runner_up.get("reasons", []))
        unique_to_top = top_reasons - runner_reasons
        for r in sorted(unique_to_top):
            lines.append(f"     + {r}")
