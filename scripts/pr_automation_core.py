"""Shared GitHub Pull Request automation engine for CivicConnect (PRs 001-120)."""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class PRSpec:
    number: int
    phase: int
    title: str
    commit_message: str
    owner: int  # 1 for Developer 1, 2 for Developer 2

    @property
    def branch_name(self) -> str:
        slug = re.sub(r"[^a-z0-9]+", "-", self.title.lower()).strip("-")[:42]
        return f"pr-{self.number:03d}-{slug}"


# All 120 PRs across Phases 1-12, split evenly: odd PRs -> Developer 1, even PRs -> Developer 2
_RAW_PRS = [
    # PHASE 1 – Project Foundation and Configuration (001-010)
    (1, 1, "Initialize CivicConnect repository structure", "chore: initialize CivicConnect project structure"),
    (2, 1, "Configure Django backend project", "chore(backend): configure Django project"),
    (3, 1, "Initialize React frontend with Vite", "chore(frontend): initialize React application"),
    (4, 1, "Configure MySQL database connectivity", "feat(database): configure MySQL integration"),
    (5, 1, "Add environment variable management", "chore(config): add environment configuration"),
    (6, 1, "Configure Django modular applications", "refactor(backend): organize Django applications"),
    (7, 1, "Configure frontend routing architecture", "feat(frontend): configure application routing"),
    (8, 1, "Add reusable frontend layout components", "feat(ui): implement reusable application layouts"),
    (9, 1, "Configure Docker development environment", "chore(docker): configure development containers"),
    (10, 1, "Add initial project documentation", "docs: add project setup documentation"),
    # PHASE 2 – Authentication and User Management (011-020)
    (11, 2, "Implement custom Django user model", "feat(accounts): implement custom user model"),
    (12, 2, "Add citizen registration functionality", "feat(auth): implement citizen registration"),
    (13, 2, "Implement JWT authentication", "feat(auth): implement JWT authentication"),
    (14, 2, "Add secure login and logout workflows", "feat(auth): implement login and logout"),
    (15, 2, "Implement refresh token handling", "feat(auth): add refresh token support"),
    (16, 2, "Add password reset functionality", "feat(auth): implement password recovery"),
    (17, 2, "Implement user profile management", "feat(accounts): add user profile management"),
    (18, 2, "Add account activation and deactivation", "feat(accounts): implement account status management"),
    (19, 2, "Implement login attempt protection", "feat(security): protect authentication endpoints"),
    (20, 2, "Add authentication frontend integration", "feat(frontend): integrate authentication APIs"),
    # PHASE 3 – RBAC and Authorization (021-030)
    (21, 3, "Create role management models", "feat(rbac): implement role models"),
    (22, 3, "Implement permission management", "feat(rbac): add permission management"),
    (23, 3, "Add Super Admin role and privileges", "feat(rbac): implement Super Admin permissions"),
    (24, 3, "Add Municipal Admin permissions", "feat(rbac): implement municipal admin role"),
    (25, 3, "Add Department Admin permissions", "feat(rbac): implement department admin role"),
    (26, 3, "Add Field Officer permissions", "feat(rbac): implement field officer role"),
    (27, 3, "Add Citizen and Reviewer permissions", "feat(rbac): implement citizen and reviewer roles"),
    (28, 3, "Implement backend permission classes", "feat(rbac): enforce backend authorization"),
    (29, 3, "Implement object-level access restrictions", "feat(rbac): enforce object-level permissions"),
    (30, 3, "Add role-protected frontend navigation", "feat(frontend): implement role-based navigation"),
    # PHASE 4 – Citizen Management (031-040)
    (31, 4, "Create citizen dashboard", "feat(citizens): implement citizen dashboard"),
    (32, 4, "Add citizen profile editing", "feat(citizens): support profile updates"),
    (33, 4, "Implement citizen address management", "feat(citizens): add address management"),
    (34, 4, "Add municipality selection", "feat(locations): implement municipality selection"),
    (35, 4, "Add ward selection and management", "feat(locations): implement ward selection"),
    (36, 4, "Create citizen complaint history", "feat(citizens): implement complaint history"),
    (37, 4, "Add citizen dashboard statistics", "feat(citizens): add dashboard statistics"),
    (38, 4, "Implement citizen account settings", "feat(citizens): add account settings"),
    (39, 4, "Add citizen document upload functionality", "feat(citizens): implement document uploads"),
    (40, 4, "Improve citizen portal responsiveness", "feat(ui): optimize citizen portal responsiveness"),
    # PHASE 5 – Complaint Registration and Management (041-050)
    (41, 5, "Create complaint database models", "feat(complaints): implement complaint models"),
    (42, 5, "Add complaint category management", "feat(complaints): implement category management"),
    (43, 5, "Implement complaint submission API", "feat(complaints): add complaint submission API"),
    (44, 5, "Add unique complaint reference generation", "feat(complaints): generate unique reference numbers"),
    (45, 5, "Implement complaint attachment uploads", "feat(complaints): support attachment uploads"),
    (46, 5, "Add complaint location information", "feat(complaints): capture complaint locations"),
    (47, 5, "Build citizen complaint submission form", "feat(frontend): implement complaint submission form"),
    (48, 5, "Implement complaint listing and pagination", "feat(complaints): add complaint listing and pagination"),
    (49, 5, "Add complaint search and filters", "feat(complaints): implement search and filters"),
    (50, 5, "Build complaint details and tracking page", "feat(frontend): implement complaint tracking"),
    # PHASE 6 – Complaint Lifecycle and Verification (051-060)
    (51, 6, "Implement complaint status management", "feat(complaints): implement status management"),
    (52, 6, "Add complaint status transition validation", "feat(complaints): validate status transitions"),
    (53, 6, "Implement complaint status history", "feat(complaints): maintain status history"),
    (54, 6, "Add complaint priority management", "feat(complaints): implement priority management"),
    (55, 6, "Implement complaint verification workflow", "feat(complaints): add verification workflow"),
    (56, 6, "Add additional information request workflow", "feat(complaints): support information requests"),
    (57, 6, "Implement complaint rejection handling", "feat(complaints): implement rejection workflow"),
    (58, 6, "Add complaint reopening functionality", "feat(complaints): support complaint reopening"),
    (59, 6, "Implement complaint progress timeline", "feat(frontend): add complaint progress timeline"),
    (60, 6, "Add complaint lifecycle integration tests", "test(complaints): cover complaint lifecycle workflows"),
    # PHASE 7 – Department and Municipal Administration (061-070)
    (61, 7, "Create department management models", "feat(departments): implement department models"),
    (62, 7, "Implement department creation and editing", "feat(departments): add department management APIs"),
    (63, 7, "Add department administrator assignment", "feat(departments): assign department administrators"),
    (64, 7, "Implement municipal administration dashboard", "feat(municipality): add administration dashboard"),
    (65, 7, "Add municipal zone management", "feat(municipality): implement zone management"),
    (66, 7, "Implement ward administration", "feat(municipality): add ward administration"),
    (67, 7, "Add department-wise complaint filtering", "feat(departments): filter department complaints"),
    (68, 7, "Implement department workload monitoring", "feat(departments): monitor departmental workload"),
    (69, 7, "Add administrative account management", "feat(admin): implement account management"),
    (70, 7, "Implement Super Admin dashboard", "feat(admin): implement Super Admin dashboard"),
    # PHASE 8 – Assignment and Field Operations (071-080)
    (71, 8, "Create complaint assignment models", "feat(assignments): implement assignment models"),
    (72, 8, "Implement officer assignment API", "feat(assignments): add officer assignment API"),
    (73, 8, "Add complaint reassignment workflow", "feat(assignments): support complaint reassignment"),
    (74, 8, "Implement assignment history", "feat(assignments): maintain assignment history"),
    (75, 8, "Create field officer dashboard", "feat(field-operations): implement officer dashboard"),
    (76, 8, "Add field officer task management", "feat(field-operations): implement task management"),
    (77, 8, "Implement investigation notes", "feat(field-operations): add investigation notes"),
    (78, 8, "Add field progress updates", "feat(field-operations): support progress updates"),
    (79, 8, "Implement resolution evidence uploads", "feat(field-operations): upload resolution evidence"),
    (80, 8, "Add resolution submission and approval", "feat(resolution): implement approval workflow"),
    # PHASE 9 – SLA, Escalation and Notifications (081-090)
    (81, 9, "Create SLA policy management", "feat(sla): implement SLA policies"),
    (82, 9, "Add complaint resolution deadlines", "feat(sla): calculate resolution deadlines"),
    (83, 9, "Implement overdue complaint detection", "feat(sla): detect overdue complaints"),
    (84, 9, "Configure Celery and Redis", "chore(tasks): configure Celery and Redis"),
    (85, 9, "Implement automatic complaint escalation", "feat(escalation): automate complaint escalation"),
    (86, 9, "Create notification management models", "feat(notifications): implement notification models"),
    (87, 9, "Add in-app notification functionality", "feat(notifications): implement in-app notifications"),
    (88, 9, "Integrate email notifications", "feat(notifications): integrate email delivery"),
    (89, 9, "Add notification preferences", "feat(notifications): implement notification preferences"),
    (90, 9, "Build notification center", "feat(frontend): implement notification center"),
    # PHASE 10 – Maps, Feedback and Audit Management (091-100)
    (91, 10, "Integrate Leaflet and OpenStreetMap", "feat(maps): integrate interactive maps"),
    (92, 10, "Add complaint location selection", "feat(maps): implement location selection"),
    (93, 10, "Implement complaint map visualization", "feat(maps): display complaints geographically"),
    (94, 10, "Add ward-wise complaint distribution", "feat(analytics): add ward-wise distribution"),
    (95, 10, "Create citizen feedback models", "feat(feedback): implement feedback models"),
    (96, 10, "Implement complaint rating functionality", "feat(feedback): add complaint ratings"),
    (97, 10, "Add complaint dispute and review workflow", "feat(reviews): implement grievance review"),
    (98, 10, "Implement audit logging models", "feat(audit): implement audit logging"),
    (99, 10, "Add administrative audit log viewer", "feat(audit): add audit log management"),
    (100, 10, "Implement audit log access restrictions", "feat(audit): secure audit log access"),
    # PHASE 11 – Analytics and Reporting (101-110)
    (101, 11, "Implement overall complaint analytics", "feat(analytics): add complaint overview"),
    (102, 11, "Add department performance analytics", "feat(analytics): implement department metrics"),
    (103, 11, "Implement complaint category analytics", "feat(analytics): add category distribution"),
    (104, 11, "Add monthly complaint trend charts", "feat(analytics): visualize monthly trends"),
    (105, 11, "Implement resolution time analytics", "feat(analytics): track resolution performance"),
    (106, 11, "Add SLA compliance dashboard", "feat(analytics): implement SLA reporting"),
    (107, 11, "Implement CSV report export", "feat(reports): support CSV exports"),
    (108, 11, "Add Excel report generation", "feat(reports): implement Excel exports"),
    (109, 11, "Implement PDF report generation", "feat(reports): implement PDF exports"),
    (110, 11, "Add advanced report filtering", "feat(reports): implement advanced filtering"),
    # PHASE 12 – Security, Testing, CI/CD and Final Improvements (111-120)
    (111, 12, "Add backend authentication and RBAC tests", "test(rbac): cover authentication and authorization"),
    (112, 12, "Add department data isolation tests", "test(security): verify department data isolation"),
    (113, 12, "Implement secure file upload validation", "feat(security): validate uploaded files"),
    (114, 12, "Add API rate limiting", "feat(security): implement API rate limiting"),
    (115, 12, "Add frontend integration test coverage", "test(frontend): cover major application workflows"),
    (116, 12, "Add end-to-end citizen grievance tests", "test(e2e): cover citizen grievance lifecycle"),
    (117, 12, "Configure GitHub Actions CI workflow", "ci: add GitHub Actions pipeline"),
    (118, 12, "Add automated code quality checks", "ci: configure automated code quality checks"),
    (119, 12, "Add Docker production configuration", "chore(deployment): prepare production Docker setup"),
    (120, 12, "Finalize application documentation and setup", "docs: finalize CivicConnect documentation"),
]

ALL_PRS: List[PRSpec] = [
    PRSpec(number=num, phase=phase, title=title, commit_message=msg, owner=1 if num % 2 == 1 else 2)
    for num, phase, title, msg in _RAW_PRS
]


def _run_git(args: List[str], env: Optional[dict] = None, mask: str = "") -> str:
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    proc = subprocess.run(
        ["git", *args],
        capture_output=True,
        text=True,
        env=merged_env,
        check=False,
    )
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout).strip()
        if mask:
            err = err.replace(mask, "***")
        raise RuntimeError(f"git {' '.join(args)} failed: {err}")
    return proc.stdout.strip()


def _detect_repo(explicit_repo: Optional[str]) -> str:
    if explicit_repo:
        return explicit_repo
    env_repo = os.environ.get("GITHUB_REPOSITORY")
    if env_repo:
        return env_repo
    remote_url = _run_git(["remote", "get-url", "origin"])
    match = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", remote_url)
    if not match:
        raise RuntimeError(
            f"Could not parse GitHub owner/repo from origin '{remote_url}'. Pass --repo owner/repo."
        )
    return match.group(1)


def _github_request(method: str, path: str, token: str, payload: Optional[dict] = None) -> dict:
    url = f"https://api.github.com{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8")
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API {method} {path} -> {exc.code}: {body}") from exc


def _create_pr(repo: str, token: str, head: str, base: str, pr: PRSpec) -> int:
    body_text = (
        f"### Phase {pr.phase} – PR {pr.number:03d}\n\n"
        f"- **Title**: {pr.title}\n"
        f"- **Commit**: `{pr.commit_message}`\n"
        f"- **Developer**: Developer {pr.owner}\n"
    )
    try:
        res = _github_request(
            "POST",
            f"/repos/{repo}/pulls",
            token,
            {"title": pr.title, "head": head, "base": base, "body": body_text},
        )
        return res["number"]
    except RuntimeError as exc:
        if "A pull request already exists" in str(exc) or "422" in str(exc):
            owner_name = repo.split("/")[0]
            existing = _github_request(
                "GET", f"/repos/{repo}/pulls?head={owner_name}:{head}&state=open", token
            )
            if isinstance(existing, list) and existing:
                return existing[0]["number"]
        raise


def _merge_pr(repo: str, token: str, pr_number: int, commit_title: str, no_wait: bool) -> None:
    attempts = 2 if no_wait else 5
    for attempt in range(attempts):
        try:
            _github_request(
                "PUT",
                f"/repos/{repo}/pulls/{pr_number}/merge",
                token,
                {"commit_title": commit_title, "merge_method": "squash"},
            )
            return
        except RuntimeError as exc:
            if attempt < attempts - 1 and ("405" in str(exc) or "409" in str(exc)):
                time.sleep(1.5)
                continue
            raise


def execute_pr(
    pr: PRSpec,
    *,
    git_name: str,
    git_email: str,
    token: str,
    repo: str,
    base: str,
    push: bool,
    merge: bool,
    allow_empty: bool,
    no_wait: bool,
) -> None:
    print(f"[PR {pr.number:03d}] {pr.title} (branch: {pr.branch_name})")
    _run_git(["checkout", base])
    if push:
        try:
            _run_git(["pull", "--ff-only", "origin", base])
        except RuntimeError:
            pass

    # Recreate branch cleanly from base
    subprocess.run(["git", "branch", "-D", pr.branch_name], capture_output=True)
    _run_git(["checkout", "-b", pr.branch_name])

    commit_env = {
        "GIT_AUTHOR_NAME": git_name,
        "GIT_AUTHOR_EMAIL": git_email,
        "GIT_COMMITTER_NAME": git_name,
        "GIT_COMMITTER_EMAIL": git_email,
    }
    commit_args = ["commit", "-m", pr.commit_message]
    if allow_empty:
        commit_args.insert(1, "--allow-empty")
    _run_git(commit_args, env=commit_env)

    if push:
        auth_remote = f"https://x-access-token:{token}@github.com/{repo}.git"
        _run_git(["push", "-u", auth_remote, pr.branch_name, "--force"], mask=token)
        pr_number = _create_pr(repo, token, pr.branch_name, base, pr)
        print(f"  -> Opened PR #{pr_number}: https://github.com/{repo}/pull/{pr_number}")
        if merge:
            _merge_pr(repo, token, pr_number, pr.commit_message, no_wait)
            print(f"  -> Merged PR #{pr_number}")
            try:
                _run_git(["push", auth_remote, "--delete", pr.branch_name], mask=token)
            except RuntimeError:
                pass

    _run_git(["checkout", base])
    if push and merge:
        try:
            _run_git(["pull", "--ff-only", "origin", base])
        except RuntimeError:
            pass


def run_cli(developer_id: int) -> int:
    parser = argparse.ArgumentParser(
        description=f"CivicConnect Developer {developer_id} PR Automation (120-PR Plan)"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help=f"List PRs assigned to Developer {developer_id}")

    for cmd_name in ("run-all", "run-one"):
        p = sub.add_parser(cmd_name)
        if cmd_name == "run-one":
            p.add_argument("--pr", type=int, required=True, help="PR number (1-120)")
        else:
            p.add_argument("--start", type=int, default=1, help="Start PR number")
            p.add_argument("--end", type=int, default=120, help="End PR number")
        p.add_argument("--push", action="store_true", help="Push branches and open GitHub PRs")
        p.add_argument("--merge", action="store_true", help="Merge opened GitHub PRs into base")
        p.add_argument("--allow-empty", action="store_true", help="Allow empty commits")
        p.add_argument("--no-wait", action="store_true", help="Skip long merge polling waits")
        p.add_argument("--repo", default=None, help="GitHub repo (owner/name)")
        p.add_argument("--base", default="main", help="Base branch (default: main)")

    args = parser.parse_args()
    my_prs = [p for p in ALL_PRS if p.owner == developer_id]

    if args.command == "list":
        for p in my_prs:
            print(f"PR {p.number:03d} | Phase {p.phase:02d} | {p.title} | {p.commit_message}")
        print(f"Total assigned to Developer {developer_id}: {len(my_prs)} PRs")
        return 0

    name_var = f"DEV{developer_id}_GIT_NAME"
    email_var = f"DEV{developer_id}_GIT_EMAIL"
    token_var = f"DEVELOPER_{developer_id}_GITHUB_TOKEN"

    git_name = os.environ.get(name_var) or f"Developer {developer_id}"
    git_email = os.environ.get(email_var) or f"dev{developer_id}@civicconnect.local"
    token = os.environ.get(token_var, "")

    if args.push and not token:
        print(f"Error: {token_var} environment variable is required with --push.", file=sys.stderr)
        return 1

    repo = _detect_repo(args.repo) if args.push else (args.repo or "local/civicconnect")

    if args.command == "run-one":
        targets = [p for p in my_prs if p.number == args.pr]
        if not targets:
            print(f"Error: PR {args.pr:03d} is not assigned to Developer {developer_id}.", file=sys.stderr)
            return 1
    else:
        targets = [p for p in my_prs if args.start <= p.number <= args.end]

    for pr in targets:
        execute_pr(
            pr,
            git_name=git_name,
            git_email=git_email,
            token=token,
            repo=repo,
            base=args.base,
            push=args.push,
            merge=args.merge,
            allow_empty=args.allow_empty,
            no_wait=args.no_wait,
        )

    print(f"Completed {len(targets)} PR(s) for Developer {developer_id}.")
    return 0
