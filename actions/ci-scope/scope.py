"""Classify a checkout. Reuse successful PR checks only for the identical merge inputs."""
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root, stderr=subprocess.PIPE)


def examples(root, revision, path):
    """Compare whole fenced examples, including edits that leave both fences intact."""
    if not git(root, "--literal-pathspecs", "ls-tree", "-z", revision, "--", path):
        return []
    text = git(root, "show", f"{revision}:{path}").decode()
    blocks = []
    fence = None
    for line in text.splitlines():
        stripped = line.lstrip()
        if fence is None:
            match = re.match(r"(`{3,}|~{3,})", stripped)
            if not match:
                continue
            fence = match[1]
            blocks.append([line])
        else:
            blocks[-1].append(line)
            if stripped.rstrip() == fence:
                fence = None
    return blocks


def classify(root, base, test_inputs):
    root = root.resolve()
    if not re.fullmatch("[0-9a-f]{40}", base):
        return None
    try:
        # Keep both owners on moves. Empty diffs cannot classify a change.
        names = git(root, "diff", "--no-renames", "--name-only", "-z", base, "HEAD", "--")
    except subprocess.CalledProcessError:
        return None
    paths = [os.fsdecode(p) for p in names.split(b"\0") if p]
    if not paths:
        return None
    mode = "docs"
    for path in paths:
        if path not in ("README.md", "MIGRATION.md") and not (
                path.startswith("docs/") and path.endswith(".md")):
            if mode == "docs":
                mode = "run"
            continue
        if (path in test_inputs or path.startswith(("docs/examples/", "docs/experiments/"))
                or examples(root, base, path) != examples(root, "HEAD", path)):
            mode = "full"
        # Check newly added local references, including in mixed changes.
        patch = git(root, "--literal-pathspecs", "diff", "--no-renames", "-U0",
                    base, "HEAD", "--", path).decode()
        for line in patch.splitlines():
            if not line.startswith("+"):
                continue
            for link in re.findall(r"\]\(([^)\s]+)", line):
                url = urlsplit(link.strip("<>"))
                if url.scheme or url.netloc or not url.path:
                    continue
                target = unquote(url.path)
                parent = root if target.startswith("/") else (root / path).parent
                dest = (parent / target.lstrip("/")).resolve()
                if not dest.is_relative_to(root) or not dest.exists():
                    raise ValueError(f"{path!r} has a broken local reference {link!r}")
    return mode


def api(endpoint):
    return json.loads(subprocess.check_output(["gh", "api", endpoint], timeout=10))


def verified(repo, workflow, base, tree):
    """Match the GitHub-generated PR merge commit, never a PR artifact or branch name."""
    try:
        runs = api(f"repos/{repo}/actions/workflows/{workflow}/runs"
                   "?event=pull_request&status=success&per_page=10")
        for run in runs["workflow_runs"]:
            title = run["display_title"]
            if (run["event"] != "pull_request" or run["conclusion"] != "success"
                    or run["path"] != f".github/workflows/{workflow}"
                    or (run["head_repository"] or {}).get("full_name") != repo
                    or not re.fullmatch("CI [0-9a-f]{40}", title)):
                continue
            merge = api(f"repos/{repo}/git/commits/{title[3:]}")
            if ([p["sha"] for p in merge["parents"]] == [base, run["head_sha"]]
                    and merge["tree"]["sha"] == tree):
                print("Verified PR merge", title[3:], "for tree", tree)
                return True
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, AttributeError):
        print("No reliable PR evidence available. Running checks.")
    return False


def main():
    root = Path.cwd()
    env = os.environ
    base = env["BASE"]
    mode = classify(root, base, env["TEST_INPUTS"].splitlines())
    if mode is None:
        mode = "full"
    elif mode != "docs" and env["GITHUB_EVENT_NAME"] == "push" and env["GITHUB_REF"] == "refs/heads/main":
        tree = git(root, "rev-parse", "HEAD^{tree}").decode().strip()
        workflow = env["GITHUB_WORKFLOW_REF"].split("@")[0].split("/")[-1]
        if verified(env["GITHUB_REPOSITORY"], workflow, base, tree):
            mode = "reused"
    print("CI scope", mode)
    with open(env["GITHUB_OUTPUT"], "a") as out:
        print(f"scope={mode}", file=out)
        print("base=" + (base if mode == "run" else ""), file=out)


if __name__ == "__main__":
    main()
