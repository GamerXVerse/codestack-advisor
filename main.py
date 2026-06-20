#!/usr/bin/env python3
import argparse
import json
import sys
import os

from analyzer import analyze_codebase
from intent_parser import parse_intent
from ranker import rank_tools
from explainer import generate_explanation


def main():
    parser = argparse.ArgumentParser(
        description="Codestack Advisor - AI tool recommendation system for developer codebases",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py ./my-project --goal "improve accuracy"
  python main.py ./my-project --goal "reduce cost and make production ready"
  python main.py ./my-project --goal "add time series forecasting"
  python main.py ./my-project
        """,
    )
    parser.add_argument(
        "repo_path",
        help="Path to the local codebase directory",
    )
    parser.add_argument(
        "--goal", "-g",
        default="",
        help="User goal (e.g. 'improve accuracy', 'reduce cost', 'make production ready')",
    )
    parser.add_argument(
        "--top", "-n",
        type=int,
        default=5,
        help="Number of top tools to display (default: 5)",
    )
    parser.add_argument(
        "--json", "-j",
        action="store_true",
        help="Output results as JSON instead of human-readable format",
    )
    parser.add_argument(
        "--all", "-a",
        action="store_true",
        help="Show all ranked tools, not just top N",
    )

    args = parser.parse_args()

    repo_path = os.path.abspath(args.repo_path)
    if not os.path.isdir(repo_path):
        print(f"Error: '{args.repo_path}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    codebase_summary = analyze_codebase(repo_path)

    intent_metrics = parse_intent(args.goal)

    ranked = rank_tools(codebase_summary, intent_metrics)

    if args.json:
        output = {
            "codebase_summary": codebase_summary,
            "intent_metrics": intent_metrics,
            "ranked_tools": ranked[:args.top] if not args.all else ranked,
        }
        print(json.dumps(output, indent=2))
    else:
        _print_results(codebase_summary, intent_metrics, ranked, args)


def _print_results(codebase_summary, intent_metrics, ranked, args):
    header_width = 70

    print("=" * header_width)
    print("  CODESTACK ADVISOR")
    print("=" * header_width)
    print()

    print("[1] CODEBASE SUMMARY")
    print("-" * header_width)
    print(f"  Path:            {codebase_summary['repo_path']}")
    print(f"  Files analyzed:  {codebase_summary['total_files_analyzed']}")
    print(f"  Primary language: {codebase_summary.get('primary_language', 'unknown')}")
    print(f"  Stack:           {', '.join(codebase_summary['stack']) if codebase_summary['stack'] else 'unknown'}")
    print(f"  Project type:    {', '.join(codebase_summary['project_type']) if codebase_summary['project_type'] else 'general'}")
    if codebase_summary.get("libraries_detected"):
        print(f"  Libraries:       {', '.join(codebase_summary['libraries_detected'])}")
    if codebase_summary.get("domain_signals"):
        sigs = codebase_summary["domain_signals"]
        print(f"  Domain signals:  {', '.join(f'{k}({v})' for k, v in list(sigs.items())[:5])}")
    print()

    print("[2] DETECTED STACK")
    print("-" * header_width)
    ext_counts = codebase_summary.get("extension_counts", {})
    if ext_counts:
        top_exts = sorted(ext_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        for lang, count in top_exts:
            bar = "#" * min(count, 40)
            print(f"  {lang:<20} {count:>4}  {bar}")
    else:
        print("  No recognizable files found.")
    print()

    print("[3] USER INTENT METRICS")
    print("-" * header_width)
    if intent_metrics["raw_goal"]:
        print(f'  Goal:            "{intent_metrics["raw_goal"]}"')
    else:
        print("  Goal:            (none specified)")
    print(f"  Cost-sensitive:  {intent_metrics['cost_sensitive']}")
    print(f"  Debuggable:      {intent_metrics['debuggable']}")
    print(f"  Production-ready:{intent_metrics['production_ready']}")
    if intent_metrics["focus"]:
        print(f"  Focus:           {', '.join(intent_metrics['focus'])}")
    if intent_metrics["domains"]:
        print(f"  Target domains:  {', '.join(intent_metrics['domains'])}")
    print()

    print("[4] RANKED TOOLS")
    print("-" * header_width)

    top_n = len(ranked) if args.all else args.top
    for rank, tool in enumerate(ranked[:top_n], 1):
        bar = _score_bar(tool["score"], tool["max_score"], width=30)
        cost_badge = "FREE" if tool["cost"] == "free" else tool["cost"].upper()
        print(f"  #{rank:<2} {tool['name']:<25} Score: {tool['score']:>5.1f}  [{bar}]")
        print(f"       Cost: {cost_badge:<10} Use case: {tool['use_case']}")
        print(f"       Strengths: {tool['strengths']}")
        if rank <= 3:
            for reason in tool["reasons"]:
                print(f"         - {reason}")
        print()

    print("[5] EXPLANATION")
    print("-" * header_width)
    explanation = generate_explanation(codebase_summary, intent_metrics, ranked)
    print(explanation)


def _score_bar(score, max_score, width=30):
    ratio = max(0, min(score / max_score, 1))
    filled = int(ratio * width)
    empty = width - filled
    return "#" * filled + "-" * empty


if __name__ == "__main__":
    main()
