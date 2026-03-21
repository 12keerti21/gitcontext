"""Tests for semantic analysis: call graph, side effects, role detection."""

from __future__ import annotations

import os
import tempfile

import pytest

from git_context.pipeline.semantic import (
    ArchitecturalRole,
    SideEffectType,
    build_call_graph,
    detect_role_for_file,
    detect_side_effects,
    generate_module_summary,
    run_semantic_analysis,
    ModuleSemantics,
    FunctionNode,
)
from git_context.pipeline.models import FileInfo, FileTier


# ── Helpers ──────────────────────────────────────────────────────────────────

def _make_file_info(path: str, ext: str = ".py") -> FileInfo:
    return FileInfo(path=path, size_bytes=100, extension=ext)


def _write_temp(tmp_dir: str, rel_path: str, content: str) -> str:
    full = os.path.join(tmp_dir, rel_path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    return full


# ── Side Effect Detection ─────────────────────────────────────────────────────

class TestSideEffects:
    def test_database_pattern(self):
        source = "result = db.session.query(User).filter(User.id == uid).first()"
        effects = detect_side_effects(source, [])
        assert SideEffectType.DATABASE in effects

    def test_network_pattern(self):
        source = "response = requests.get('https://api.example.com/users')"
        effects = detect_side_effects(source, [])
        assert SideEffectType.NETWORK in effects

    def test_filesystem_pattern(self):
        source = "with open('output.txt', 'w') as f:\n    f.write(data)"
        effects = detect_side_effects(source, [])
        assert SideEffectType.FILESYSTEM in effects

    def test_pure_function(self):
        source = "def add(a, b):\n    return a + b"
        effects = detect_side_effects(source, [])
        assert effects == [SideEffectType.PURE]

    def test_multiple_effects(self):
        source = "db.session.query(User)\nlogger.info('done')"
        effects = detect_side_effects(source, [])
        assert SideEffectType.DATABASE in effects
        assert SideEffectType.LOGGING in effects

    def test_import_based_detection(self):
        # sqlalchemy import → DATABASE
        effects = detect_side_effects("def noop(): pass", ["sqlalchemy"])
        assert SideEffectType.DATABASE in effects

    def test_logging_pattern(self):
        source = "logger.info('Processing request')\nprint('done')"
        effects = detect_side_effects(source, [])
        assert SideEffectType.LOGGING in effects

    def test_severity_order(self):
        # DATABASE should appear before LOGGING
        source = "db.session.query(User)\nlogger.info('x')"
        effects = detect_side_effects(source, [])
        db_idx = effects.index(SideEffectType.DATABASE)
        log_idx = effects.index(SideEffectType.LOGGING)
        assert db_idx < log_idx


# ── Role Detection ────────────────────────────────────────────────────────────

class TestRoleDetection:
    def test_route_handler(self):
        source = "@app.get('/users')\nasync def get_users(request):\n    return users"
        role, conf = detect_role_for_file("src/routes/users.py", source, [])
        assert role == ArchitecturalRole.ROUTE_HANDLER
        assert conf > 0

    def test_model_by_base_class(self):
        source = "class User(BaseModel):\n    id: int\n    name: str"
        role, conf = detect_role_for_file("src/models/user.py", source, [])
        assert role == ArchitecturalRole.MODEL

    def test_test_by_name_prefix(self):
        source = "def test_verify_token():\n    assert True"
        role, conf = detect_role_for_file("tests/test_auth.py", source, [])
        assert role == ArchitecturalRole.TEST

    def test_repository_by_name(self):
        source = "class UserRepository:\n    def find(self, id): pass"
        role, conf = detect_role_for_file("src/repos/user_repository.py", source, [])
        assert role == ArchitecturalRole.REPOSITORY

    def test_service_by_name(self):
        source = "class AuthService:\n    def login(self, user, password): pass"
        role, conf = detect_role_for_file("src/services/auth_service.py", source, [])
        assert role == ArchitecturalRole.SERVICE

    def test_config_by_name(self):
        source = "DEBUG = True\nSECRET_KEY = os.getenv('SECRET')"
        role, conf = detect_role_for_file("config/settings.py", source, [])
        assert role == ArchitecturalRole.CONFIG

    def test_cli_command_by_decorator(self):
        source = "@click.command()\ndef deploy(ctx): pass"
        role, conf = detect_role_for_file("cli/commands.py", source, [])
        assert role == ArchitecturalRole.CLI_COMMAND

    def test_validator_by_name(self):
        source = "def validate_email(value):\n    if '@' not in value: raise ValueError"
        role, conf = detect_role_for_file("src/validators.py", source, [])
        assert role == ArchitecturalRole.VALIDATOR


# ── Call Graph ────────────────────────────────────────────────────────────────

class TestCallGraph:
    def test_intra_file_calls(self, tmp_path):
        source = (
            "def alpha():\n    return beta()\n\n"
            "def beta():\n    return gamma()\n\n"
            "def gamma():\n    return 42\n"
        )
        rel = "src/module.py"
        _write_temp(str(tmp_path), rel, source)

        classified = {"T1": [_make_file_info(rel)]}
        funcs, edges = build_call_graph(classified, str(tmp_path), {})

        nodes = funcs.get(rel, [])
        func_names = {f.name for f in nodes}
        assert "alpha" in func_names
        assert "beta" in func_names
        assert "gamma" in func_names

        # Verify call extraction per node
        alpha_n = next(f for f in nodes if f.name == "alpha")
        beta_n  = next(f for f in nodes if f.name == "beta")
        assert "beta"  in alpha_n.calls, f"alpha.calls={alpha_n.calls}"
        assert "gamma" in beta_n.calls,  f"beta.calls={beta_n.calls}"

        # At least the alpha→beta edge must exist; beta→gamma may depend on resolution
        caller_callee = {(e.caller_func, e.callee_func) for e in edges}
        assert ("alpha", "beta") in caller_callee

    def test_called_by_backfill(self, tmp_path):
        source = "def caller():\n    callee()\n\ndef callee():\n    pass\n"
        rel = "src/mod.py"
        _write_temp(str(tmp_path), rel, source)

        classified = {"T1": [_make_file_info(rel)]}
        funcs, _ = build_call_graph(classified, str(tmp_path), {})

        callee_node = next(f for f in funcs.get(rel, []) if f.name == "callee")
        assert "caller" in callee_node.called_by

    def test_empty_file(self, tmp_path):
        rel = "src/empty.py"
        _write_temp(str(tmp_path), rel, "# empty\n")
        classified = {"T1": [_make_file_info(rel)]}
        funcs, edges = build_call_graph(classified, str(tmp_path), {})
        assert funcs.get(rel, []) == []
        assert edges == []


# ── Module Summary ─────────────────────────────────────────────────────────────

class TestModuleSummary:
    def _make_semantics(self, role, effects, fn_count=3, ext_calls=0):
        funcs = [
            FunctionNode(
                filepath="x.py", name=f"fn{i}", qualified_name=f"fn{i}",
                line_start=i, line_end=i+1, is_method=False, class_name=None,
            )
            for i in range(fn_count)
        ]
        from git_context.pipeline.semantic import CallGraphEdge
        ext = [
            CallGraphEdge("x.py", "fn0", "other.py", "helper")
            for _ in range(ext_calls)
        ]
        return ModuleSemantics(
            filepath="x.py",
            functions=funcs,
            primary_role=role,
            side_effect_profile=effects,
            internal_calls=[],
            external_calls=ext,
            summary_line="",
        )

    def test_pure_utility_summary(self):
        sem = self._make_semantics(ArchitecturalRole.UTILITY, [SideEffectType.PURE])
        summary = generate_module_summary("x.py", sem)
        assert "utility" in summary.lower()
        assert "pure" in summary.lower()

    def test_route_handler_summary(self):
        sem = self._make_semantics(
            ArchitecturalRole.ROUTE_HANDLER,
            [SideEffectType.DATABASE],
            ext_calls=2,
        )
        summary = generate_module_summary("x.py", sem)
        assert "route handler" in summary.lower()
        assert "database" in summary.lower()

    def test_external_calls_in_summary(self):
        sem = self._make_semantics(ArchitecturalRole.SERVICE, [SideEffectType.PURE], ext_calls=3)
        summary = generate_module_summary("x.py", sem)
        assert "external" in summary.lower() or "3" in summary


# ── Integration: run_semantic_analysis ────────────────────────────────────────

class TestSemanticIntegration:
    def test_three_file_fixture(self, tmp_path):
        files = {
            "routes/api.py": (
                "@app.get('/users')\n"
                "def get_users(request):\n"
                "    return user_service.list_all()\n"
            ),
            "services/user_service.py": (
                "class UserService:\n"
                "    def list_all(self):\n"
                "        return user_repo.find_all()\n"
            ),
            "repos/user_repo.py": (
                "class UserRepository:\n"
                "    def find_all(self):\n"
                "        return db.session.query(User).all()\n"
            ),
        }
        classified = {"T1": []}
        for rel, src in files.items():
            _write_temp(str(tmp_path), rel, src)
            classified["T1"].append(_make_file_info(rel))

        result = run_semantic_analysis(classified, str(tmp_path), {})

        assert len(result.modules) == 3

        # Route file should be detected as route_handler
        route_mod = result.modules.get("routes/api.py")
        assert route_mod is not None
        assert route_mod.primary_role == ArchitecturalRole.ROUTE_HANDLER

        # Repo file should have DATABASE side effect
        repo_mod = result.modules.get("repos/user_repo.py")
        assert repo_mod is not None
        assert SideEffectType.DATABASE in repo_mod.side_effect_profile

        # Architectural layers should have route_handler
        assert ArchitecturalRole.ROUTE_HANDLER.value in result.architectural_layers

    def test_hotspots_populated(self, tmp_path):
        source = (
            "def hub():\n    spoke1()\n    spoke2()\n    spoke3()\n\n"
            "def spoke1(): pass\n"
            "def spoke2(): pass\n"
            "def spoke3(): pass\n"
        )
        rel = "src/hub.py"
        _write_temp(str(tmp_path), rel, source)
        classified = {"T1": [_make_file_info(rel)]}
        result = run_semantic_analysis(classified, str(tmp_path), {})
        # hub.py should appear in hotspots since it has many edges
        assert rel in result.hotspots
