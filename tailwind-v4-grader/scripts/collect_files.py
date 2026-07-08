"""
Collect files in a project directory relevant to Tailwind v4 analysis.

Usage:
    python collect_files.py <project-path>

Output: JSON to stdout with categorized file lists and initial findings.
"""

import json
import os
import re
import sys
from pathlib import Path


def collect_files(project_path: str) -> dict:
    root = Path(project_path).resolve()
    if not root.exists():
        return {"error": f"Path does not exist: {project_path}"}

    result = {
        "project": str(root),
        "css_files": [],
        "component_files": [],
        "config_files": [],
        "package_json": None,
        "has_tailwind_config_js": False,
        "has_postcss_config": False,
        "has_prettier_plugin_tailwind": False,
        "entry_css_candidates": [],
        "findings": [],
    }

    # Walk the project, skipping node_modules, dist, build, .git
    skip_dirs = {"node_modules", "dist", "build", ".git", ".next", "out", "coverage", ".turbo"}
    css_patterns = re.compile(r"\.css$", re.I)
    component_patterns = re.compile(r"\.(jsx|tsx|vue|svelte|astro)$", re.I)
    config_patterns = re.compile(r"(tailwind\.config|postcss\.config|vite\.config|next\.config)\.(js|ts|mjs|mts)$", re.I)

    for dirpath, dirnames, filenames in os.walk(root):
        # Modify dirnames in-place to skip unwanted directories
        dirnames[:] = [d for d in dirnames if d not in skip_dirs]

        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            rel_path = os.path.relpath(filepath, root)

            if css_patterns.search(filename):
                result["css_files"].append(rel_path)
                # Check if it might be an entry CSS file (contains @import or @tailwind)
                try:
                    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                        if "@import" in content or "@tailwind" in content or "@theme" in content or "@plugin" in content:
                            result["entry_css_candidates"].append(rel_path)
                except Exception:
                    pass

            elif component_patterns.search(filename):
                result["component_files"].append(rel_path)

            elif config_patterns.search(filename):
                result["config_files"].append(rel_path)
                if "tailwind.config" in filename:
                    result["has_tailwind_config_js"] = True
                if "postcss.config" in filename:
                    result["has_postcss_config"] = True

            elif filename == "package.json":
                result["package_json"] = rel_path
                try:
                    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                        pkg = json.load(f)
                    dev_deps = pkg.get("devDependencies", {})
                    deps = pkg.get("dependencies", {})
                    all_deps = {**dev_deps, **deps}
                    if "prettier-plugin-tailwindcss" in all_deps:
                        result["has_prettier_plugin_tailwind"] = True
                except Exception:
                    pass

    # Generate findings
    if result["has_tailwind_config_js"]:
        result["findings"].append({
            "severity": "medium",
            "category": "configuration",
            "message": "tailwind.config.js still exists. v4 uses @theme in CSS instead.",
        })

    if result["has_postcss_config"]:
        result["findings"].append({
            "severity": "low",
            "category": "configuration",
            "message": "postcss.config.js exists. v4 handles imports and vendor prefixes natively.",
        })

    if not result["has_prettier_plugin_tailwind"]:
        result["findings"].append({
            "severity": "medium",
            "category": "class_organization",
            "message": "prettier-plugin-tailwindcss is not installed. Install for automatic class sorting.",
        })

    # Summary
    result["summary"] = {
        "css_files": len(result["css_files"]),
        "component_files": len(result["component_files"]),
        "config_files": len(result["config_files"]),
        "entry_css_candidates": len(result["entry_css_candidates"]),
    }

    return result


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Usage: python collect_files.py <project-path>"}))
        sys.exit(1)

    result = collect_files(sys.argv[1])
    print(json.dumps(result, indent=2))
