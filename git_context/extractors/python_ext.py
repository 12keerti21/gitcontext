"""Tree-sitter based Python extractor."""

from __future__ import annotations

from git_context.extractors.base import BaseExtractor
from git_context.pipeline.models import FileTier

ROUTE_DECORATORS = {
    "app.route", "app.get", "app.post", "app.put", "app.delete", "app.patch",
    "router.get", "router.post", "router.put", "router.delete", "router.patch",
    "blueprint.route", "api.route", "bp.route", "bp.get", "bp.post",
    "router.route", "view", "api_view",
}

IMPORTANT_FUNC_NAMES = {
    "main", "setup", "configure", "init", "create_app", "make_app",
    "create_server", "application", "get_app",
}


def _get_parser():
    try:
        import tree_sitter_python as ts_python
        from tree_sitter import Language, Parser
        lang = Language(ts_python.language())
        parser = Parser(lang)
        return parser
    except Exception:
        return None


def _node_text(node, source_bytes: bytes) -> str:
    return source_bytes[node.start_byte:node.end_byte].decode(errors="replace")


def _first_line(text: str) -> str:
    return text.splitlines()[0] if text.strip() else ""


def _count_lines(node) -> int:
    return node.end_point[0] - node.start_point[0] + 1


def _get_docstring(body_node, source_bytes: bytes) -> str | None:
    """Return the first docstring from a body node, if present."""
    if body_node is None:
        return None
    for child in body_node.children:
        if child.type == "expression_statement":
            for sub in child.children:
                if sub.type == "string":
                    raw = _node_text(sub, source_bytes)
                    # Strip quotes and get first line
                    inner = raw.strip("\"'").strip()
                    if inner.startswith('"""') or inner.startswith("'''"):
                        inner = inner[3:]
                    first = inner.splitlines()[0].strip().rstrip('"').rstrip("'")
                    return first if first else None
        break  # Only check first statement
    return None


class PythonExtractor(BaseExtractor):
    """Extracts Python code structure using tree-sitter."""

    def extract_signatures(self, source: str, filepath: str) -> str:
        parser = _get_parser()
        if parser is None:
            return self._fallback_signatures(source, filepath)

        source_bytes = source.encode("utf-8", errors="replace")
        tree = parser.parse(source_bytes)
        root = tree.root_node

        lines: list[str] = [f"# {filepath}", ""]
        self._extract_node_sigs(root, source_bytes, lines, include_bodies=False)
        return "\n".join(lines).rstrip()

    def extract_full(self, source: str, filepath: str) -> str:
        parser = _get_parser()
        if parser is None:
            return source

        source_bytes = source.encode("utf-8", errors="replace")
        tree = parser.parse(source_bytes)
        root = tree.root_node

        lines: list[str] = [f"# {filepath}", ""]
        self._extract_node_sigs(root, source_bytes, lines, include_bodies=True)
        return "\n".join(lines).rstrip()

    def _extract_node_sigs(
        self,
        root,
        source_bytes: bytes,
        lines: list[str],
        include_bodies: bool,
        indent: str = "",
    ) -> None:
        for node in root.children:
            ntype = node.type

            if ntype in ("import_statement", "import_from_statement"):
                lines.append(f"{indent}{_node_text(node, source_bytes)}")

            elif ntype == "expression_statement":
                # Module-level docstring or __all__ or constant
                text = _node_text(node, source_bytes)
                stripped = text.strip()
                if stripped.startswith('"""') or stripped.startswith("'''"):
                    first_line = stripped.splitlines()[0][:120]
                    lines.append(f"{indent}{first_line}")
                elif stripped.startswith("__all__"):
                    lines.append(f"{indent}{stripped.splitlines()[0]}")
                elif (
                    "=" in stripped
                    and stripped.split("=")[0].strip().isupper()
                    and "\n" not in stripped
                ):
                    lines.append(f"{indent}{stripped}")

            elif ntype == "assignment":
                text = _node_text(node, source_bytes)
                stripped = text.strip()
                lhs = stripped.split("=")[0].strip()
                if lhs.isupper() or lhs == "__all__":
                    lines.append(f"{indent}{stripped}")

            elif ntype == "function_definition" or ntype == "decorated_definition":
                self._handle_function(
                    node, source_bytes, lines, include_bodies, indent
                )

            elif ntype == "class_definition":
                self._handle_class(
                    node, source_bytes, lines, include_bodies, indent
                )

    def _handle_function(
        self,
        node,
        source_bytes: bytes,
        lines: list[str],
        include_bodies: bool,
        indent: str,
    ) -> None:
        decorators: list[str] = []
        func_node = node

        if node.type == "decorated_definition":
            for child in node.children:
                if child.type == "decorator":
                    decorators.append(_node_text(child, source_bytes).strip())
                elif child.type == "function_definition":
                    func_node = child

        # Build signature line
        name_node = func_node.child_by_field_name("name")
        params_node = func_node.child_by_field_name("parameters")
        return_node = func_node.child_by_field_name("return_type")

        if name_node is None:
            return

        name = _node_text(name_node, source_bytes)
        params = _node_text(params_node, source_bytes) if params_node else "()"
        ret = f" -> {_node_text(return_node, source_bytes)}" if return_node else ""
        sig = f"{indent}def {name}{params}{ret}:"

        for dec in decorators:
            lines.append(f"{indent}{dec}")

        body_node = func_node.child_by_field_name("body")
        docstring = _get_docstring(body_node, source_bytes)
        n_lines = _count_lines(func_node)

        # Determine if we include full body
        is_route = any(
            any(rd in dec.lower() for rd in ROUTE_DECORATORS) for dec in decorators
        )
        is_important = name in IMPORTANT_FUNC_NAMES

        if include_bodies and (n_lines <= 15 or is_route or is_important):
            lines.append(_node_text(func_node, source_bytes))
        else:
            lines.append(sig)
            if docstring:
                lines.append(f'{indent}    """{docstring}"""')
            if n_lines > 15 and include_bodies:
                lines.append(f"{indent}    # ... ({n_lines} lines)")
            else:
                lines.append(f"{indent}    ...")

    def _handle_class(
        self,
        node,
        source_bytes: bytes,
        lines: list[str],
        include_bodies: bool,
        indent: str,
    ) -> None:
        decorators: list[str] = []
        class_node = node

        if node.type == "decorated_definition":
            for child in node.children:
                if child.type == "decorator":
                    decorators.append(_node_text(child, source_bytes).strip())
                elif child.type == "class_definition":
                    class_node = child

        name_node = class_node.child_by_field_name("name")
        bases_node = class_node.child_by_field_name("superclasses")
        if name_node is None:
            return

        name = _node_text(name_node, source_bytes)
        bases = f"({_node_text(bases_node, source_bytes)})" if bases_node else ""
        class_sig = f"{indent}class {name}{bases}:"

        for dec in decorators:
            lines.append(f"{indent}{dec}")
        lines.append(class_sig)

        body_node = class_node.child_by_field_name("body")
        if body_node:
            docstring = _get_docstring(body_node, source_bytes)
            if docstring:
                lines.append(f'{indent}    """{docstring}"""')

            for child in body_node.children:
                if child.type in ("function_definition", "decorated_definition"):
                    self._handle_function(
                        child, source_bytes, lines, include_bodies, indent + "    "
                    )
                elif child.type == "assignment":
                    text = _node_text(child, source_bytes).strip()
                    if ":" in text.split("=")[0]:  # type annotation
                        lines.append(f"{indent}    {text}")

        lines.append("")

    def extract_imports(self, source: str) -> list[str]:
        parser = _get_parser()
        if parser is None:
            return self._fallback_imports(source)

        source_bytes = source.encode("utf-8", errors="replace")
        tree = parser.parse(source_bytes)
        root = tree.root_node
        imports: list[str] = []

        for node in root.children:
            if node.type == "import_statement":
                for child in node.children:
                    if child.type == "dotted_name" or child.type == "aliased_import":
                        name = _node_text(child, source_bytes).split(" as ")[0].strip()
                        imports.append(name)
            elif node.type == "import_from_statement":
                # from X import Y  →  [X]
                module_node = node.child_by_field_name("module_name")
                if module_node:
                    imports.append(_node_text(module_node, source_bytes))

        return imports

    def _fallback_signatures(self, source: str, filepath: str) -> str:
        """Regex-based fallback when tree-sitter is unavailable."""
        import re
        lines_out = [f"# {filepath}"]
        for line in source.splitlines():
            s = line.strip()
            if s.startswith("def ") or s.startswith("class ") or s.startswith("async def "):
                lines_out.append(line.rstrip())
        return "\n".join(lines_out)

    def _fallback_imports(self, source: str) -> list[str]:
        import re
        imports = []
        for line in source.splitlines():
            m = re.match(r"^import\s+([\w.]+)", line.strip())
            if m:
                imports.append(m.group(1))
            m = re.match(r"^from\s+([\w.]+)\s+import", line.strip())
            if m:
                imports.append(m.group(1))
        return imports
