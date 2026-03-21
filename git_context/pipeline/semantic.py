"""
Semantic analysis module for git-context.

Runs after tree-sitter extraction (Phase 3) and before assembly (Phase 4).
Produces behavioral metadata for each file: call relationships, side effect
classifications, and architectural role tags.

All analysis is deterministic — no LLM calls, no models, pure regex + heuristics.
"""

from __future__ import annotations

import os
import re
from collections import Counter
from dataclasses import dataclass, field
from enum import Enum


# ============================================================
# DATA MODELS
# ============================================================

class SideEffectType(str, Enum):
    PURE           = "pure"
    DATABASE       = "database"
    NETWORK        = "network"
    FILESYSTEM     = "filesystem"
    STATE_MUTATION = "state_mutation"
    LOGGING        = "logging"
    PROCESS        = "process"
    ENVIRONMENT    = "environment"


class ArchitecturalRole(str, Enum):
    ROUTE_HANDLER = "route_handler"
    MIDDLEWARE    = "middleware"
    CONTROLLER    = "controller"
    SERVICE       = "service"
    REPOSITORY    = "repository"
    MODEL         = "model"
    SERIALIZER    = "serializer"
    VALIDATOR     = "validator"
    FACTORY       = "factory"
    OBSERVER      = "observer"
    SCHEDULER     = "scheduler"
    CONFIG        = "config"
    CLI_COMMAND   = "cli_command"
    TEST          = "test"
    UTILITY       = "utility"
    UNKNOWN       = "unknown"


@dataclass
class FunctionNode:
    filepath: str
    name: str
    qualified_name: str
    line_start: int
    line_end: int
    is_method: bool
    class_name: str | None
    decorators: list[str] = field(default_factory=list)
    params: list[str] = field(default_factory=list)
    calls: list[str] = field(default_factory=list)
    called_by: list[str] = field(default_factory=list)
    side_effects: list[SideEffectType] = field(default_factory=list)
    role: ArchitecturalRole = ArchitecturalRole.UNKNOWN
    role_confidence: float = 0.0


@dataclass
class CallGraphEdge:
    caller_file: str
    caller_func: str
    callee_file: str | None  # None if unresolved / external
    callee_func: str


@dataclass
class ModuleSemantics:
    filepath: str
    functions: list[FunctionNode]
    primary_role: ArchitecturalRole
    side_effect_profile: list[SideEffectType]
    internal_calls: list[CallGraphEdge]
    external_calls: list[CallGraphEdge]
    summary_line: str


@dataclass
class SemanticAnalysisResult:
    modules: dict[str, ModuleSemantics]          # filepath → semantics
    call_graph_edges: list[CallGraphEdge]
    hotspots: list[str]                           # files with highest call connectivity
    architectural_layers: dict[str, list[str]]    # role → [filepaths]
    data_flow_chains: list[list[str]]             # route_handler → ... → repository


# ============================================================
# SIDE EFFECT DETECTION
# ============================================================

# Severity order for sorting (highest first)
_SEVERITY_ORDER = [
    SideEffectType.DATABASE,
    SideEffectType.NETWORK,
    SideEffectType.FILESYSTEM,
    SideEffectType.STATE_MUTATION,
    SideEffectType.PROCESS,
    SideEffectType.ENVIRONMENT,
    SideEffectType.LOGGING,
]

_SIDE_EFFECT_SIGNATURES: dict[SideEffectType, dict] = {
    SideEffectType.DATABASE: {
        "call_patterns": [
            "execute", "commit", "rollback", "flush", "merge",
            "session.add", "session.delete", "session.query",
            ".objects.", ".filter(", ".exclude(", ".aggregate(",
            ".save(", ".delete(", ".create(", ".update(",
            ".find(", ".find_one(", ".insert(", ".update_one(",
            ".delete_one(", ".collection.", ".cursor(",
            "cursor.execute", "connection.execute",
            "SELECT ", "INSERT ", "UPDATE ", "DELETE ", "CREATE TABLE",
            "db.session", "db.execute",
            ".findMany(", ".findUnique(", ".findFirst(",
            ".createMany(", ".upsert(",
        ],
        "import_modules": [
            "sqlalchemy", "django.db", "pymongo", "psycopg",
            "mysql", "sqlite3", "redis", "pymemcache",
            "prisma", "sequelize", "mongoose", "typeorm", "drizzle",
        ],
    },
    SideEffectType.NETWORK: {
        "call_patterns": [
            "requests.", "httpx.", "aiohttp.", "urllib.",
            "fetch(", "axios.", ".get(", ".post(", ".put(", ".patch(",
            "socket.", "connect(", "send(", "recv(",
            "grpc.", "websocket",
            "smtp.", "send_mail", "send_email",
        ],
        "import_modules": [
            "requests", "httpx", "aiohttp", "urllib", "http.client",
            "socket", "grpc", "websockets", "smtplib",
            "axios", "node-fetch", "got", "superagent",
        ],
    },
    SideEffectType.FILESYSTEM: {
        "call_patterns": [
            "open(", "write(", "read(", "close(",
            "mkdir", "makedirs", "rmdir", "unlink", "remove(",
            "rename(", "replace(", "copy(", "move(",
            "Path(", "pathlib.", "os.path.",
            "fs.readFile", "fs.writeFile", "fs.mkdir",
            "readFileSync", "writeFileSync",
        ],
        "import_modules": [
            "os", "pathlib", "shutil", "tempfile", "glob",
            "fs", "path",
        ],
    },
    SideEffectType.STATE_MUTATION: {
        "call_patterns": [
            "self.", "cls.",
            "global ", "nonlocal ",
            "setState(", "useState(", "dispatch(",
            "emit(", "publish(", "notify(",
            "store.", "vuex.", "redux.",
            ".append(", ".extend(", ".update(",
            ".push(", ".pop(", ".splice(",
            ".set(", ".clear(",
        ],
        "import_modules": [],
    },
    SideEffectType.LOGGING: {
        "call_patterns": [
            "print(", "console.log", "console.error", "console.warn",
            "logger.", "logging.", "log.",
            "sentry.", "datadog.",
        ],
        "import_modules": ["logging", "loguru"],
    },
    SideEffectType.PROCESS: {
        "call_patterns": [
            "subprocess.", "os.system(", "os.popen(",
            "Popen(", "check_output(",
            "exec(", "eval(",
            "child_process", "spawn(", "execSync(",
        ],
        "import_modules": ["subprocess", "multiprocessing", "threading", "child_process"],
    },
    SideEffectType.ENVIRONMENT: {
        "call_patterns": [
            "os.environ", "os.getenv", "getenv(",
            "process.env.", "dotenv.",
            "os.getcwd", "os.uname", "platform.",
        ],
        "import_modules": ["platform", "dotenv"],
    },
}


def detect_side_effects(source: str, file_imports: list[str]) -> list[SideEffectType]:
    """Detect side effects in a file's source by pattern matching."""
    detected: set[SideEffectType] = set()

    imports_str = " ".join(file_imports).lower()

    for effect_type, sigs in _SIDE_EFFECT_SIGNATURES.items():
        # Check call patterns in source
        for pattern in sigs.get("call_patterns", []):
            if pattern in source:
                detected.add(effect_type)
                break

        # Check import modules
        for mod in sigs.get("import_modules", []):
            if mod.lower() in imports_str:
                detected.add(effect_type)
                break

    # Sort by severity order
    result = [e for e in _SEVERITY_ORDER if e in detected]
    if not result:
        result = [SideEffectType.PURE]
    return result


# ============================================================
# ROLE / PATTERN DETECTION
# ============================================================

# Each entry: list of (pattern, score) tuples
_ROLE_SIGNALS: dict[ArchitecturalRole, dict] = {
    ArchitecturalRole.ROUTE_HANDLER: {
        "decorator_re": [
            r"@app\.(get|post|put|delete|patch|route)",
            r"@router\.(get|post|put|delete|patch|route)",
            r"@api_view", r"@action",
            r"@(Get|Post|Put|Delete|Patch)Mapping",
            r"@RequestMapping", r"@RestController",
            r"@app\.route",
        ],
        "name_sub": [],
        "param_sub": ["request", "req", "res", "response"],
        "weights": {"decorator": 10, "param": 5},
    },
    ArchitecturalRole.MIDDLEWARE: {
        "decorator_re": [
            r"@middleware", r"@before_request", r"@after_request",
            r"@app\.before_", r"@app\.after_",
        ],
        "name_sub": ["middleware", "intercept", "before_", "after_"],
        "param_sub": ["next", "call_next", "get_response"],
        "weights": {"decorator": 10, "name": 4, "param": 6},
    },
    ArchitecturalRole.MODEL: {
        "decorator_re": [r"@dataclass", r"@entity", r"@table"],
        "name_sub": ["model", "entity", "schema", "record"],
        "class_bases": [
            "Model", "Base", "DeclarativeBase", "BaseModel", "Schema",
            "Document", "Entity", "Table", "TypedDict", "NamedTuple",
        ],
        "weights": {"decorator": 8, "name": 3, "base_class": 10},
    },
    ArchitecturalRole.REPOSITORY: {
        "decorator_re": [],
        "name_sub": [
            "repository", "repo", "dao", "store", "storage",
            "database", "db_", "_db",
        ],
        "weights": {"name": 8},
    },
    ArchitecturalRole.SERVICE: {
        "decorator_re": [],
        "name_sub": ["service", "manager", "handler", "processor", "engine"],
        "weights": {"name": 6},
    },
    ArchitecturalRole.SERIALIZER: {
        "decorator_re": [],
        "name_sub": ["serializer", "transformer", "mapper", "converter"],
        "class_bases": ["Serializer", "ModelSerializer", "Schema", "Marshaller"],
        "weights": {"name": 5, "base_class": 10},
    },
    ArchitecturalRole.VALIDATOR: {
        "decorator_re": [],
        "name_sub": ["validator", "validate", "checker", "verif"],
        "weights": {"name": 7},
    },
    ArchitecturalRole.FACTORY: {
        "decorator_re": [],
        "name_sub": ["factory", "builder", "creator", "maker", "provider"],
        "weights": {"name": 7},
    },
    ArchitecturalRole.OBSERVER: {
        "decorator_re": [r"@on\(", r"@event", r"@listener", r"@receiver", r"@signal"],
        "name_sub": ["listener", "handler", "subscriber", "observer", "watcher", "hook"],
        "weights": {"decorator": 8, "name": 5},
    },
    ArchitecturalRole.SCHEDULER: {
        "decorator_re": [r"@periodic", r"@cron", r"@scheduled", r"@celery", r"@task"],
        "name_sub": ["task", "job", "cron", "schedule", "worker", "periodic"],
        "weights": {"decorator": 10, "name": 5},
    },
    ArchitecturalRole.CONFIG: {
        "decorator_re": [],
        "name_sub": ["config", "settings", "options", "preferences", "constants"],
        "weights": {"name": 7},
    },
    ArchitecturalRole.CLI_COMMAND: {
        "decorator_re": [r"@click\.", r"@command", r"@app\.command", r"@group\.command"],
        "name_sub": ["command", "cmd_", "cli_"],
        "weights": {"decorator": 10, "name": 4},
    },
    ArchitecturalRole.TEST: {
        "decorator_re": [r"@pytest", r"@test", r"@mock"],
        "name_sub": ["test_", "_test", "spec_", "_spec"],
        "path_sub": ["test", "spec", "__tests__"],
        "weights": {"decorator": 8, "name": 9, "path": 7},
    },
}


def detect_role_for_file(
    filepath: str,
    source: str,
    file_imports: list[str],
) -> tuple[ArchitecturalRole, float]:
    """Detect the architectural role of a file using structural heuristics."""
    filepath_lower = filepath.lower()
    source_lower = source.lower()
    name_part = os.path.splitext(os.path.basename(filepath))[0].lower()

    scores: dict[ArchitecturalRole, float] = {}

    for role, signals in _ROLE_SIGNALS.items():
        score = 0.0
        weights = signals.get("weights", {})

        # Decorator patterns in source
        for pat in signals.get("decorator_re", []):
            if re.search(pat, source):
                score += weights.get("decorator", 5)
                break

        # Name substring match (file name or dir path)
        for sub in signals.get("name_sub", []):
            if sub in name_part or sub in filepath_lower:
                score += weights.get("name", 3)
                break

        # Class base names
        for base in signals.get("class_bases", []):
            if base in source:
                score += weights.get("base_class", 5)
                break

        # Path patterns (for test detection)
        for sub in signals.get("path_sub", []):
            if sub in filepath_lower:
                score += weights.get("path", 5)
                break

        if score > 0:
            scores[role] = score

    if not scores:
        return ArchitecturalRole.UTILITY, 0.5

    winner = max(scores, key=lambda r: scores[r])
    max_possible = max(sum(s.get("weights", {}).values()) for s in _ROLE_SIGNALS.values())
    confidence = min(scores[winner] / max_possible, 1.0)

    if scores[winner] < 3:
        return ArchitecturalRole.UTILITY, 0.5

    return winner, confidence


# ============================================================
# CALL GRAPH BUILDER (regex-based, language-agnostic)
# ============================================================

# Python builtins to exclude from call lists
_PY_BUILTINS = frozenset([
    "print", "len", "range", "enumerate", "zip", "map", "filter",
    "list", "dict", "set", "tuple", "str", "int", "float", "bool",
    "isinstance", "issubclass", "type", "hasattr", "getattr", "setattr",
    "super", "property", "staticmethod", "classmethod", "abs", "max",
    "min", "sum", "sorted", "reversed", "any", "all", "open", "input",
    "format", "repr", "id", "hash", "iter", "next", "vars", "dir",
    "callable", "hex", "oct", "bin", "chr", "ord", "round", "pow",
    "divmod", "eval", "exec", "compile", "globals", "locals",
    "raise", "return", "yield", "assert", "pass", "break", "continue",
    "if", "else", "elif", "for", "while", "with", "try", "except",
    "finally", "import", "from", "as", "class", "def", "lambda",
    "and", "or", "not", "in", "is", "True", "False", "None",
])

_FUNC_DEF_RE = re.compile(
    r"^[ \t]*(?:async\s+)?(?:def|function)\s+(\w+)\s*\(([^)]*)\)",
    re.MULTILINE,
)
_CALL_RE = re.compile(r"\b(\w+)\s*\(")
_DECORATOR_RE = re.compile(r"^\s*@(\S+)", re.MULTILINE)
_CLASS_RE = re.compile(r"^\s*class\s+(\w+)\s*(?:\(([^)]*)\))?", re.MULTILINE)


def _extract_functions_from_source(
    source: str, filepath: str
) -> list[FunctionNode]:
    """Extract function definitions and their call sites using regex."""
    lines = source.splitlines()
    functions: list[FunctionNode] = []

    # Pre-gather all decorators by line number
    deco_by_line: dict[int, list[str]] = {}
    for m in _DECORATOR_RE.finditer(source):
        line_no = source[:m.start()].count("\n")
        deco_by_line.setdefault(line_no, []).append(m.group(1))

    # Gather all class definitions and their line ranges
    class_ranges: list[tuple[int, int, str, list[str]]] = []
    for m in _CLASS_RE.finditer(source):
        start_line = source[:m.start()].count("\n")
        bases = [b.strip() for b in (m.group(2) or "").split(",") if b.strip()]
        class_ranges.append((start_line, len(lines), m.group(1), bases))

    def _class_at_line(line_no: int) -> tuple[str | None, list[str]]:
        for cls_start, cls_end, cls_name, bases in reversed(class_ranges):
            if cls_start < line_no <= cls_end:
                return cls_name, bases
        return None, []

    # Extract function definitions
    for m in _FUNC_DEF_RE.finditer(source):
        line_start = source[:m.start()].count("\n")
        name = m.group(1)
        params_raw = m.group(2)
        params = [
            p.strip().split(":")[0].split("=")[0].strip()
            for p in params_raw.split(",") if p.strip()
        ]
        params = [p for p in params if p and re.match(r"^\w+$", p)]

        # Collect decorators (look back up to 5 lines)
        decorators: list[str] = []
        for offset in range(1, 6):
            check = line_start - offset
            if check in deco_by_line:
                decorators = deco_by_line[check] + decorators

        # Determine class context
        class_name, class_bases = _class_at_line(line_start)
        is_method = class_name is not None and bool(params and params[0] in ("self", "cls"))

        # Extract function body to find calls
        body_lines: list[str] = []
        if line_start + 1 < len(lines):
            base_indent = len(lines[line_start]) - len(lines[line_start].lstrip())
            j = line_start + 1
            while j < len(lines):
                ln = lines[j]
                if ln.strip() == "":
                    body_lines.append(ln)
                    j += 1
                    continue
                cur_indent = len(ln) - len(ln.lstrip())
                if cur_indent <= base_indent:
                    break
                body_lines.append(ln)
                j += 1
            line_end = j - 1
        else:
            line_end = line_start

        body = "\n".join(body_lines)
        raw_calls = set(_CALL_RE.findall(body))
        calls = [c for c in raw_calls if c not in _PY_BUILTINS and c != name]

        qualified = f"{class_name}.{name}" if class_name else name

        functions.append(FunctionNode(
            filepath=filepath,
            name=name,
            qualified_name=qualified,
            line_start=line_start,
            line_end=line_end,
            is_method=is_method,
            class_name=class_name,
            decorators=decorators,
            params=params,
            calls=calls,
        ))

    return functions


def build_call_graph(
    classified_files: dict[str, list],
    repo_dir: str,
    import_map: dict[str, list[str]],
) -> tuple[dict[str, list[FunctionNode]], list[CallGraphEdge]]:
    """Build an intra-file and cross-file call graph.

    Returns (filepath→[FunctionNode], [CallGraphEdge]).
    """
    all_functions: dict[str, list[FunctionNode]] = {}
    all_edges: list[CallGraphEdge] = []

    # Only process T0/T1/T2 files
    target_tiers = {"T0", "T1", "T2"}
    files_to_process = [
        fi
        for tier, flist in classified_files.items()
        if tier in target_tiers
        for fi in flist
    ]

    # Build a name→filepath index so we can resolve cross-file calls
    name_to_files: dict[str, list[str]] = {}

    for fi in files_to_process:
        full_path = os.path.join(repo_dir, fi.path)
        try:
            source = open(full_path, encoding="utf-8", errors="replace").read()
        except OSError:
            continue

        funcs = _extract_functions_from_source(source, fi.path)
        all_functions[fi.path] = funcs

        for fn in funcs:
            name_to_files.setdefault(fn.name, []).append(fi.path)

    # Build edges and backfill called_by
    for filepath, funcs in all_functions.items():
        for fn in funcs:
            for call_name in fn.calls:
                # Check same-file first
                same_file_match = any(
                    f.name == call_name for f in funcs if f.name != fn.name
                )
                if same_file_match:
                    edge = CallGraphEdge(
                        caller_file=filepath,
                        caller_func=fn.qualified_name,
                        callee_file=filepath,
                        callee_func=call_name,
                    )
                    all_edges.append(edge)
                elif call_name in name_to_files:
                    # Cross-file call
                    target_files = [f for f in name_to_files[call_name] if f != filepath]
                    if target_files:
                        edge = CallGraphEdge(
                            caller_file=filepath,
                            caller_func=fn.qualified_name,
                            callee_file=target_files[0],
                            callee_func=call_name,
                        )
                        all_edges.append(edge)

    # Backfill called_by
    called_by_map: dict[tuple[str, str], list[str]] = {}
    for edge in all_edges:
        key = (edge.callee_file or "", edge.callee_func)
        called_by_map.setdefault(key, []).append(edge.caller_func)

    for filepath, funcs in all_functions.items():
        for fn in funcs:
            fn.called_by = called_by_map.get((filepath, fn.name), [])

    return all_functions, all_edges


# ============================================================
# MODULE SUMMARY GENERATOR
# ============================================================

def generate_module_summary(filepath: str, semantics: ModuleSemantics) -> str:
    """Generate a deterministic one-line semantic summary for a file."""
    role_str = semantics.primary_role.value.replace("_", " ")
    fn_count = len(semantics.functions)

    effects = [e for e in semantics.side_effect_profile if e != SideEffectType.PURE]
    if not effects:
        purity = "pure" if fn_count > 0 else "no functions"
    elif len(effects) == 1:
        purity = f"{effects[0].value}"
    else:
        purity = ", ".join(e.value for e in effects[:2])
        if len(effects) > 2:
            purity += f" +{len(effects) - 2} more"

    ext_call_count = len(semantics.external_calls)

    parts = [f"{role_str.title()} — {fn_count} function{'s' if fn_count != 1 else ''}"]
    if fn_count > 0:
        parts.append(f"({purity})")
    if ext_call_count > 0:
        parts.append(f"calls {ext_call_count} external module{'s' if ext_call_count != 1 else ''}")

    return " ".join(parts)


# ============================================================
# SEMANTIC ORCHESTRATOR
# ============================================================

def run_semantic_analysis(
    classified_files: dict[str, list],
    repo_dir: str,
    import_map: dict[str, list[str]],
) -> SemanticAnalysisResult:
    """Master function that runs all analyzers and combines results.

    Steps:
    1. Build call graph across T0/T1/T2 files
    2. Detect side effects and roles per file
    3. Aggregate per-module semantics
    4. Compute repo-wide insights: hotspots, layers, data flow chains
    """
    # Step 1: Build call graph
    all_functions, all_edges = build_call_graph(classified_files, repo_dir, import_map)

    # Step 2 & 3: Per-file analysis
    modules: dict[str, ModuleSemantics] = {}
    target_tiers = {"T0", "T1", "T2"}

    for tier, flist in classified_files.items():
        if tier not in target_tiers:
            continue
        for fi in flist:
            full_path = os.path.join(repo_dir, fi.path)
            try:
                source = open(full_path, encoding="utf-8", errors="replace").read()
            except OSError:
                source = ""

            file_imports = import_map.get(fi.path, [])
            side_effects = detect_side_effects(source, file_imports)
            role, confidence = detect_role_for_file(fi.path, source, file_imports)

            funcs = all_functions.get(fi.path, [])
            for fn in funcs:
                fn.role = role
                fn.role_confidence = confidence
                fn.side_effects = side_effects

            # Partition edges for this file
            internal = [e for e in all_edges if e.caller_file == fi.path and e.callee_file == fi.path]
            external = [e for e in all_edges if e.caller_file == fi.path and e.callee_file != fi.path]

            sem = ModuleSemantics(
                filepath=fi.path,
                functions=funcs,
                primary_role=role,
                side_effect_profile=side_effects,
                internal_calls=internal,
                external_calls=external,
                summary_line="",
            )
            sem.summary_line = generate_module_summary(fi.path, sem)
            modules[fi.path] = sem

    # Step 4: Repo-wide insights

    # Hotspots: files with highest combined in + out edge count
    edge_count: dict[str, int] = {}
    for edge in all_edges:
        edge_count[edge.caller_file] = edge_count.get(edge.caller_file, 0) + 1
        if edge.callee_file:
            edge_count[edge.callee_file] = edge_count.get(edge.callee_file, 0) + 1
    hotspots = sorted(edge_count, key=lambda f: -edge_count[f])[:10]

    # Architectural layers: group by primary_role
    architectural_layers: dict[str, list[str]] = {}
    for fp, mod in modules.items():
        role_key = mod.primary_role.value
        architectural_layers.setdefault(role_key, []).append(fp)

    # Data flow chains: route_handler → service → repository
    route_files = architectural_layers.get(ArchitecturalRole.ROUTE_HANDLER.value, [])
    service_files = set(architectural_layers.get(ArchitecturalRole.SERVICE.value, []))
    repo_files = set(architectural_layers.get(ArchitecturalRole.REPOSITORY.value, []))

    data_flow_chains: list[list[str]] = []
    for rf in route_files[:5]:
        chain: list[str] = [rf]
        mod = modules.get(rf)
        if mod:
            for ext_edge in mod.external_calls:
                if ext_edge.callee_file in service_files:
                    chain.append(ext_edge.callee_file)
                    svc_mod = modules.get(ext_edge.callee_file)
                    if svc_mod:
                        for svc_edge in svc_mod.external_calls:
                            if svc_edge.callee_file in repo_files:
                                chain.append(svc_edge.callee_file)
                                break
                    break
        if len(chain) > 1:
            data_flow_chains.append(chain)

    return SemanticAnalysisResult(
        modules=modules,
        call_graph_edges=all_edges,
        hotspots=hotspots,
        architectural_layers=architectural_layers,
        data_flow_chains=data_flow_chains,
    )
