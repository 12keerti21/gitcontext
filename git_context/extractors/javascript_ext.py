"""Tree-sitter based JavaScript/TypeScript extractor."""

from __future__ import annotations

import re

from git_context.extractors.base import BaseExtractor

ROUTE_PATTERNS = re.compile(
    r"\b(app|router|server|api|handle|route)\.(get|post|put|delete|patch|use|all)\s*\("
)
IMPORTANT_FUNC_NAMES = {
    "main", "setup", "configure", "init", "createApp", "createServer",
    "bootstrap", "start", "run", "handler", "default",
}


def _get_parser(is_ts: bool):
    try:
        from tree_sitter import Language, Parser
        if is_ts:
            import tree_sitter_typescript as ts_ts
            lang = Language(ts_ts.language_typescript())
        else:
            import tree_sitter_javascript as ts_js
            lang = Language(ts_js.language())
        return Parser(lang)
    except Exception:
        return None


def _node_text(node, source_bytes: bytes) -> str:
    return source_bytes[node.start_byte:node.end_byte].decode(errors="replace")


def _count_lines(node) -> int:
    return node.end_point[0] - node.start_point[0] + 1


class JavaScriptExtractor(BaseExtractor):
    """Extracts JS/TS structure using tree-sitter."""

    def _is_ts(self, filepath: str) -> bool:
        return filepath.lower().endswith((".ts", ".tsx", ".mts", ".cts"))

    def extract_signatures(self, source: str, filepath: str) -> str:
        parser = _get_parser(self._is_ts(filepath))
        if parser is None:
            return self._fallback_signatures(source, filepath)

        source_bytes = source.encode("utf-8", errors="replace")
        tree = parser.parse(source_bytes)
        root = tree.root_node
        lines: list[str] = [f"// {filepath}", ""]
        self._collect(root, source_bytes, lines, include_bodies=False)
        return "\n".join(lines).rstrip()

    def extract_full(self, source: str, filepath: str) -> str:
        parser = _get_parser(self._is_ts(filepath))
        if parser is None:
            return source

        source_bytes = source.encode("utf-8", errors="replace")
        tree = parser.parse(source_bytes)
        root = tree.root_node
        lines: list[str] = [f"// {filepath}", ""]
        self._collect(root, source_bytes, lines, include_bodies=True)
        return "\n".join(lines).rstrip()

    def _collect(
        self,
        root,
        source_bytes: bytes,
        lines: list[str],
        include_bodies: bool,
    ) -> None:
        for node in root.children:
            ntype = node.type
            text = _node_text(node, source_bytes)

            if ntype == "import_statement":
                lines.append(text.strip())

            elif ntype in (
                "export_statement",
                "export_default_declaration",
                "export_named_declaration",
            ):
                self._handle_export(node, source_bytes, lines, include_bodies)

            elif ntype == "function_declaration":
                self._handle_func_decl(node, source_bytes, lines, include_bodies)

            elif ntype in ("class_declaration", "abstract_class_declaration"):
                self._handle_class(node, source_bytes, lines, include_bodies)

            elif ntype == "lexical_declaration" or ntype == "variable_declaration":
                self._handle_var_decl(node, source_bytes, lines, include_bodies)

            # TypeScript-specific top-level declarations
            elif ntype in (
                "interface_declaration",
                "type_alias_declaration",
                "enum_declaration",
            ):
                lines.append(text.rstrip())

    def _handle_export(
        self, node, source_bytes: bytes, lines: list[str], include_bodies: bool
    ) -> None:
        text = _node_text(node, source_bytes)
        for child in node.children:
            ct = child.type
            if ct == "function_declaration":
                self._handle_func_decl(child, source_bytes, lines, include_bodies, "export ")
                return
            elif ct in ("class_declaration", "abstract_class_declaration"):
                self._handle_class(child, source_bytes, lines, include_bodies, "export ")
                return
            elif ct in ("lexical_declaration", "variable_declaration"):
                self._handle_var_decl(child, source_bytes, lines, include_bodies, "export ")
                return
            elif ct in ("interface_declaration", "type_alias_declaration", "enum_declaration"):
                lines.append(_node_text(child, source_bytes).rstrip())
                return
        # Fallback: export default ...
        first_line = text.splitlines()[0].rstrip()
        if "export default" in first_line:
            lines.append(first_line)

    def _handle_func_decl(
        self,
        node,
        source_bytes: bytes,
        lines: list[str],
        include_bodies: bool,
        prefix: str = "",
    ) -> None:
        name_node = node.child_by_field_name("name")
        params_node = node.child_by_field_name("parameters")
        ret_node = node.child_by_field_name("return_type")
        is_async = any(c.type == "async" for c in node.children)

        name = _node_text(name_node, source_bytes) if name_node else "anonymous"
        params = _node_text(params_node, source_bytes) if params_node else "()"
        ret = f": {_node_text(ret_node, source_bytes)}" if ret_node else ""
        async_kw = "async " if is_async else ""

        n_lines = _count_lines(node)
        is_important = name in IMPORTANT_FUNC_NAMES

        if include_bodies and (n_lines <= 15 or is_important):
            lines.append(_node_text(node, source_bytes))
        else:
            lines.append(f"{prefix}{async_kw}function {name}{params}{ret} {{...}}")

    def _handle_class(
        self,
        node,
        source_bytes: bytes,
        lines: list[str],
        include_bodies: bool,
        prefix: str = "",
    ) -> None:
        name_node = node.child_by_field_name("name")
        name = _node_text(name_node, source_bytes) if name_node else "AnonymousClass"
        lines.append(f"{prefix}class {name} {{")

        body = node.child_by_field_name("body")
        if body:
            for child in body.children:
                ct = child.type
                if ct in ("method_definition", "public_field_definition",
                          "abstract_method_signature"):
                    text = _node_text(child, source_bytes)
                    first = text.splitlines()[0].rstrip()
                    n_lines = _count_lines(child)
                    if include_bodies and n_lines <= 15:
                        lines.append(f"  {text.rstrip()}")
                    else:
                        lines.append(f"  {first}")
        lines.append("}")
        lines.append("")

    def _handle_var_decl(
        self,
        node,
        source_bytes: bytes,
        lines: list[str],
        include_bodies: bool,
        prefix: str = "",
    ) -> None:
        text = _node_text(node, source_bytes)
        first_line = text.splitlines()[0].rstrip()

        # Check if it's an arrow function assignment
        if "=>" in text or "function" in text:
            n_lines = _count_lines(node)
            full_text = text.strip()
            name_match = re.match(r"(?:const|let|var)\s+(\w+)", first_line)
            name = name_match.group(1) if name_match else ""

            is_important = name in IMPORTANT_FUNC_NAMES
            is_route = bool(ROUTE_PATTERNS.search(full_text))

            if include_bodies and (n_lines <= 15 or is_important or is_route):
                lines.append(f"{prefix}{full_text}")
            else:
                lines.append(f"{prefix}{first_line} {{...}}")
        else:
            # Just a const/let/var
            lines.append(f"{prefix}{first_line}")

    def extract_imports(self, source: str) -> list[str]:
        imports: list[str] = []
        # ES6 imports
        for m in re.finditer(r"""import\s+.*?\s+from\s+['"]([^'"]+)['"]""", source):
            imports.append(m.group(1))
        # require()
        for m in re.finditer(r"""require\s*\(\s*['"]([^'"]+)['"]\s*\)""", source):
            imports.append(m.group(1))
        # dynamic import()
        for m in re.finditer(r"""import\s*\(\s*['"]([^'"]+)['"]\s*\)""", source):
            imports.append(m.group(1))
        return list(dict.fromkeys(imports))  # deduplicate preserving order

    def _fallback_signatures(self, source: str, filepath: str) -> str:
        lines_out = [f"// {filepath}"]
        for line in source.splitlines():
            s = line.strip()
            if (
                s.startswith("function ")
                or s.startswith("async function ")
                or s.startswith("class ")
                or s.startswith("export ")
                or s.startswith("import ")
                or re.match(r"(const|let|var)\s+\w+\s*=\s*(async\s*)?\(", s)
            ):
                lines_out.append(line.rstrip())
        return "\n".join(lines_out)
