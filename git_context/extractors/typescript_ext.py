"""Tree-sitter based TypeScript extractor.

Extends JavaScriptExtractor with TypeScript-specific constructs:
- Interfaces (with full member extraction)
- Type aliases (including complex generics and union/intersection types)
- Enums (with member values)
- Decorators (class and method level)
- Abstract classes and abstract methods
- Access modifiers (public/private/protected/readonly)
- Constructor parameter properties  (e.g. constructor(private readonly x: T))
- Generic type parameters on classes and functions
- Namespace / module declarations
- Declaration merging  (declare module, declare global)
- `satisfies` and `as const` are preserved on variable declarations

Tree-sitter node types covered (typescript grammar):
  interface_declaration, type_alias_declaration, enum_declaration,
  ambient_declaration, module_declaration (namespace/module keyword),
  decorator, abstract_class_declaration, accessibility_modifier,
  readonly, override_modifier, type_parameters, type_annotation,
  public_field_definition (with type), method_signature,
  index_signature, constructor_type, construct_signature,
  call_signature, property_signature.
"""

from __future__ import annotations

import re

from git_context.extractors.javascript_ext import (
    JavaScriptExtractor,
    _count_lines,
    _node_text,
)

# ── TS-specific important names ───────────────────────────────────────────────

_TS_IMPORTANT_FUNC_NAMES = {
    "main", "setup", "configure", "init", "createApp", "createServer",
    "bootstrap", "start", "run", "handler", "default", "factory",
    "create", "build", "middleware", "resolve", "getServerSideProps",
    "getStaticProps", "getStaticPaths", "loader", "action",
}

# Decorator names that signal HTTP route handlers (NestJS, routing-controllers)
_ROUTE_DECORATORS = {
    "Get", "Post", "Put", "Patch", "Delete", "Options", "Head",
    "All", "Route", "Controller", "Resolver", "Query", "Mutation",
    "Subscription",
}


def _get_ts_parser():
    """Return a tree-sitter Parser configured for TypeScript (not TSX)."""
    try:
        import tree_sitter_typescript as ts_ts
        from tree_sitter import Language, Parser
        return Parser(Language(ts_ts.language_typescript()))
    except Exception:
        return None


def _get_tsx_parser():
    """Return a tree-sitter Parser configured for TSX."""
    try:
        import tree_sitter_typescript as ts_ts
        from tree_sitter import Language, Parser
        return Parser(Language(ts_ts.language_tsx()))
    except Exception:
        return None


def _collect_decorators(node, source_bytes: bytes) -> list[str]:
    """Return decorator strings that immediately precede a node (siblings)."""
    decorators: list[str] = []
    parent = node.parent
    if parent is None:
        return decorators
    siblings = parent.children
    idx = next((i for i, s in enumerate(siblings) if s.id == node.id), None)
    if idx is None:
        return decorators
    for sib in reversed(siblings[:idx]):
        if sib.type == "decorator":
            decorators.insert(0, _node_text(sib, source_bytes).strip())
        elif sib.type not in ("comment", "\n"):
            break
    return decorators


def _format_type_params(node, source_bytes: bytes) -> str:
    """Extract the raw text of a type_parameters node."""
    tp = node.child_by_field_name("type_parameters")
    if tp:
        return _node_text(tp, source_bytes)
    return ""


def _has_route_decorator(decorators: list[str]) -> bool:
    for d in decorators:
        name = d.lstrip("@").split("(")[0].strip()
        if name in _ROUTE_DECORATORS:
            return True
    return False


# ── Main extractor ────────────────────────────────────────────────────────────

class TypeScriptExtractor(JavaScriptExtractor):
    """TypeScript-aware extractor. Falls back to JavaScriptExtractor for JS."""

    # ------------------------------------------------------------------
    # Public interface (overrides BaseExtractor)
    # ------------------------------------------------------------------

    def extract_signatures(self, source: str, filepath: str) -> str:
        parser = self._ts_parser(filepath)
        if parser is None:
            return self._fallback_signatures(source, filepath)
        sb = source.encode("utf-8", errors="replace")
        tree = parser.parse(sb)
        lines: list[str] = [f"// {filepath}", ""]
        self._ts_collect(tree.root_node, sb, lines, include_bodies=False)
        return "\n".join(lines).rstrip()

    def extract_full(self, source: str, filepath: str) -> str:
        parser = self._ts_parser(filepath)
        if parser is None:
            return source
        sb = source.encode("utf-8", errors="replace")
        tree = parser.parse(sb)
        lines: list[str] = [f"// {filepath}", ""]
        self._ts_collect(tree.root_node, sb, lines, include_bodies=True)
        return "\n".join(lines).rstrip()

    # ------------------------------------------------------------------
    # Parser selection
    # ------------------------------------------------------------------

    def _ts_parser(self, filepath: str):
        fp = filepath.lower()
        if fp.endswith((".tsx", ".cts", ".mts")):
            return _get_tsx_parser() or _get_ts_parser()
        return _get_ts_parser()

    # ------------------------------------------------------------------
    # Top-level collector (TS-aware replacement for _collect)
    # ------------------------------------------------------------------

    def _ts_collect(
        self,
        root,
        sb: bytes,
        lines: list[str],
        include_bodies: bool,
        indent: str = "",
    ) -> None:
        for node in root.children:
            ntype = node.type

            # Skip decorators — picked up by their target node
            if ntype == "decorator":
                continue

            if ntype == "import_statement":
                lines.append(indent + _node_text(node, sb).strip())

            elif ntype in (
                "export_statement",
                "export_default_declaration",
                "export_named_declaration",
            ):
                self._ts_handle_export(node, sb, lines, include_bodies, indent)

            elif ntype == "function_declaration":
                decorators = _collect_decorators(node, sb)
                self._ts_handle_func(node, sb, lines, include_bodies, indent, decorators=decorators)

            elif ntype in ("class_declaration", "abstract_class_declaration"):
                decorators = _collect_decorators(node, sb)
                self._ts_handle_class(node, sb, lines, include_bodies, indent, decorators=decorators)

            elif ntype in ("lexical_declaration", "variable_declaration"):
                self._ts_handle_var(node, sb, lines, include_bodies, indent)

            # ── TS-only top-level ──────────────────────────────────────
            elif ntype == "interface_declaration":
                self._handle_interface(node, sb, lines, indent)

            elif ntype == "type_alias_declaration":
                self._handle_type_alias(node, sb, lines, indent)

            elif ntype == "enum_declaration":
                self._handle_enum(node, sb, lines, indent)

            elif ntype in ("module_declaration", "ambient_declaration"):
                self._handle_namespace(node, sb, lines, include_bodies, indent)

            elif ntype == "expression_statement":
                # Catch top-level router.get(...) / app.use(...) patterns
                text = _node_text(node, sb)
                if re.match(
                    r"\s*(app|router|server|api|handle|route)\.(get|post|put|delete|patch|use|all)\s*\(",
                    text,
                ):
                    lines.append(indent + text.splitlines()[0].rstrip())


    def _ts_handle_export(
        self,
        node,
        sb: bytes,
        lines: list[str],
        include_bodies: bool,
        indent: str,
    ) -> None:
        # Decorators on an exported class/function appear as direct children
        # of this export_statement node (preceding the declaration), not as
        # preceding siblings of the export_statement itself.
        inline_decorators = [
            _node_text(c, sb).strip() for c in node.children if c.type == "decorator"
        ]

        for child in node.children:
            ct = child.type
            decorators = inline_decorators or _collect_decorators(node, sb)

            if ct == "function_declaration":
                self._ts_handle_func(child, sb, lines, include_bodies, indent, "export ", decorators)
                return
            elif ct in ("class_declaration", "abstract_class_declaration"):
                self._ts_handle_class(child, sb, lines, include_bodies, indent, "export ", decorators)
                return
            elif ct in ("lexical_declaration", "variable_declaration"):
                self._ts_handle_var(child, sb, lines, include_bodies, indent, "export ")
                return
            elif ct == "interface_declaration":
                self._handle_interface(child, sb, lines, indent, "export ")
                return
            elif ct == "type_alias_declaration":
                self._handle_type_alias(child, sb, lines, indent, "export ")
                return
            elif ct == "enum_declaration":
                self._handle_enum(child, sb, lines, indent, "export ")
                return
            elif ct in ("module_declaration", "ambient_declaration"):
                self._handle_namespace(child, sb, lines, include_bodies, indent)
                return

        text = _node_text(node, sb)
        first = text.splitlines()[0].rstrip()
        if "export default" in first or "export {" in first:
            lines.append(indent + first)



    def _ts_handle_func(
        self,
        node,
        sb: bytes,
        lines: list[str],
        include_bodies: bool,
        indent: str,
        prefix: str = "",
        decorators: list[str] | None = None,
    ) -> None:
        decorators = decorators or []
        name_node = node.child_by_field_name("name")
        params_node = node.child_by_field_name("parameters")
        ret_node = node.child_by_field_name("return_type")
        is_async = any(c.type == "async" for c in node.children)

        name = _node_text(name_node, sb) if name_node else "anonymous"
        params = _node_text(params_node, sb) if params_node else "()"
        ret = _node_text(ret_node, sb) if ret_node else ""
        type_params = _format_type_params(node, sb)
        async_kw = "async " if is_async else ""

        n_lines = _count_lines(node)
        is_important = name in _TS_IMPORTANT_FUNC_NAMES
        is_route = _has_route_decorator(decorators)

        for d in decorators:
            lines.append(indent + d)

        if include_bodies and (n_lines <= 15 or is_important or is_route):
            lines.append(indent + _node_text(node, sb).rstrip())
        else:
            lines.append(
                f"{indent}{prefix}{async_kw}function {name}{type_params}{params}{ret} {{...}}"
            )
        lines.append("")

    # ------------------------------------------------------------------
    # Class declaration (abstract or concrete)
    # ------------------------------------------------------------------

    def _ts_handle_class(
        self,
        node,
        sb: bytes,
        lines: list[str],
        include_bodies: bool,
        indent: str,
        prefix: str = "",
        decorators: list[str] | None = None,
    ) -> None:
        decorators = decorators or []
        name_node = node.child_by_field_name("name")
        name = _node_text(name_node, sb) if name_node else "AnonymousClass"
        type_params = _format_type_params(node, sb)

        # Heritage (extends / implements)
        heritage = ""
        for child in node.children:
            if child.type in ("class_heritage", "extends_clause", "implements_clause"):
                heritage += " " + _node_text(child, sb).strip()

        is_abstract = node.type == "abstract_class_declaration"
        abstract_kw = "abstract " if is_abstract else ""

        for d in decorators:
            lines.append(indent + d)
        lines.append(f"{indent}{prefix}{abstract_kw}class {name}{type_params}{heritage} {{")

        body = node.child_by_field_name("body")
        if body:
            self._ts_collect_class_body(body, sb, lines, include_bodies, indent + "  ")

        lines.append(indent + "}")
        lines.append("")

    def _ts_collect_class_body(
        self,
        body,
        sb: bytes,
        lines: list[str],
        include_bodies: bool,
        indent: str,
    ) -> None:
        pending_decorators: list[str] = []
        for child in body.children:
            ct = child.type

            if ct == "decorator":
                pending_decorators.append(_node_text(child, sb).strip())
                continue

            if ct in (
                "method_definition",
                "abstract_method_signature",
                "method_signature",
            ):
                self._ts_handle_method(
                    child, sb, lines, include_bodies, indent, pending_decorators
                )
                pending_decorators = []

            elif ct in (
                "public_field_definition",
                "abstract_field_definition",
                "field_definition",
                "property_signature",
            ):
                text = _node_text(child, sb)
                first = text.splitlines()[0].rstrip()
                lines.append(f"{indent}{first}")
                pending_decorators = []

            elif ct == "index_signature":
                lines.append(f"{indent}{_node_text(child, sb).strip()}")
                pending_decorators = []

            elif ct == "accessibility_modifier":
                pass  # Part of the next sibling, not standalone

            else:
                pending_decorators = []

    def _ts_handle_method(
        self,
        node,
        sb: bytes,
        lines: list[str],
        include_bodies: bool,
        indent: str,
        decorators: list[str],
    ) -> None:
        text = _node_text(node, sb)
        first = text.splitlines()[0].rstrip()
        n_lines = _count_lines(node)

        # Extract name for importance check
        name_node = node.child_by_field_name("name")
        name = _node_text(name_node, sb).strip() if name_node else ""
        is_important = name in _TS_IMPORTANT_FUNC_NAMES or name in ("constructor",)
        is_route = _has_route_decorator(decorators)

        for d in decorators:
            lines.append(f"{indent}{d}")

        if include_bodies and (n_lines <= 15 or is_important or is_route):
            lines.append(f"{indent}{text.rstrip()}")
        else:
            # Signature only — strip body, stub it like Go/Java extractors do.
            # If the entire method (incl. body) is already on one line
            # (e.g. `constructor(x: T) {}`), keep it as-is rather than
            # double-appending a stub.
            if n_lines == 1:
                lines.append(f"{indent}{text.rstrip()}")
            elif first.endswith("{"):
                lines.append(f"{indent}{first[:-1].rstrip()} {{ ... }}")
            else:
                lines.append(f"{indent}{first} {{ ... }}")

        lines.append("")

    # ------------------------------------------------------------------
    # Variable / arrow function declaration
    # ------------------------------------------------------------------

    def _ts_handle_var(
        self,
        node,
        sb: bytes,
        lines: list[str],
        include_bodies: bool,
        indent: str,
        prefix: str = "",
    ) -> None:
        text = _node_text(node, sb)
        first_line = text.splitlines()[0].rstrip()
        n_lines = _count_lines(node)

        is_func_like = "=>" in text or re.search(r"\bfunction\b", text)

        if is_func_like:
            name_match = re.match(r"(?:const|let|var)\s+(\w+)", first_line)
            name = name_match.group(1) if name_match else ""
            is_important = name in _TS_IMPORTANT_FUNC_NAMES
            is_route = bool(
                re.search(
                    r"\b(app|router|server|api|handle|route)\.(get|post|put|delete|patch|use|all)\s*\(",
                    text,
                )
            )

            if include_bodies and (n_lines <= 15 or is_important or is_route):
                lines.append(f"{indent}{prefix}{text.strip()}")
            elif n_lines == 1:
                # Entire declaration (incl. body) already fits on one line.
                lines.append(f"{indent}{prefix}{first_line}")
            else:
                lines.append(f"{indent}{prefix}{self._stub_open_line(first_line)}")
        elif n_lines == 1:
            lines.append(f"{indent}{prefix}{first_line}")
        else:
            # Multi-line array/object literal (e.g. `const X: T[] = [` ... `]`)
            # — not a function, but still spans multiple lines, so stub it
            # with a closing bracket so the output stays syntactically sane.
            lines.append(f"{indent}{prefix}{self._stub_open_line(first_line)}")

        lines.append("")

    @staticmethod
    def _stub_open_line(first_line: str) -> str:
        """Close a truncated declaration line with whatever brackets are
        still open at end-of-line.

        Scans the full line tracking bracket depth (ignoring brackets inside
        string/template literals) and appends closers for anything left
        unmatched, innermost-first:
          `const X = [` -> `const X = [ ... ]`
          `const X = {` -> `const X = { ... }`
          `create<T>((set, get) => ({` -> `create<T>((set, get) => ({ ... }))`
        """
        stripped = first_line.rstrip()
        closers = {"[": "]", "{": "}", "(": ")"}
        openers = set(closers.keys())
        closing_chars = set(closers.values())

        stack: list[str] = []
        in_string: str | None = None
        i = 0
        while i < len(stripped):
            ch = stripped[i]
            if in_string:
                if ch == "\\":
                    i += 1  # skip escaped char
                elif ch == in_string:
                    in_string = None
            elif ch in ("'", '"', "`"):
                in_string = ch
            elif ch in openers:
                stack.append(ch)
            elif ch in closing_chars:
                if stack and closers[stack[-1]] == ch:
                    stack.pop()
            i += 1

        if not stack:
            return f"{stripped} {{ ... }}"

        close_str = "".join(closers[c] for c in reversed(stack))
        return f"{stripped} ... {close_str}"

    # ------------------------------------------------------------------
    # TS-only: interface
    # ------------------------------------------------------------------

    def _handle_interface(
        self,
        node,
        sb: bytes,
        lines: list[str],
        indent: str,
        prefix: str = "",
    ) -> None:
        name_node = node.child_by_field_name("name")
        name = _node_text(name_node, sb) if name_node else "UnknownInterface"
        type_params = _format_type_params(node, sb)

        # extends clause
        extends = ""
        for child in node.children:
            if child.type == "extends_type_clause":
                extends = " " + _node_text(child, sb).strip()

        lines.append(f"{indent}{prefix}interface {name}{type_params}{extends} {{")

        body = node.child_by_field_name("body")
        if body:
            for child in body.children:
                ct = child.type
                if ct in (
                    "property_signature",
                    "method_signature",
                    "index_signature",
                    "construct_signature",
                    "call_signature",
                ):
                    # One line per member — strip optional trailing semicolon/comma
                    member = _node_text(child, sb).strip().rstrip(";,")
                    lines.append(f"{indent}  {member};")

        lines.append(f"{indent}}}")
        lines.append("")

    # ------------------------------------------------------------------
    # TS-only: type alias
    # ------------------------------------------------------------------

    def _handle_type_alias(
        self,
        node,
        sb: bytes,
        lines: list[str],
        indent: str,
        prefix: str = "",
    ) -> None:
        # Full text for type aliases — they can be complex generics/conditionals
        # but are almost always single conceptual units (rarely > 30 lines).
        # We keep the full definition so the LLM understands the type contract.
        n_lines = _count_lines(node)
        if n_lines <= 30:
            lines.append(indent + _node_text(node, sb).rstrip())
        else:
            # Very long type: emit just the header line
            name_node = node.child_by_field_name("name")
            name = _node_text(name_node, sb) if name_node else "Type"
            type_params = _format_type_params(node, sb)
            lines.append(f"{indent}{prefix}type {name}{type_params} = ... // {n_lines} lines")
        lines.append("")

    # ------------------------------------------------------------------
    # TS-only: enum
    # ------------------------------------------------------------------

    def _handle_enum(
        self,
        node,
        sb: bytes,
        lines: list[str],
        indent: str,
        prefix: str = "",
    ) -> None:
        name_node = node.child_by_field_name("name")
        name = _node_text(name_node, sb) if name_node else "UnknownEnum"
        is_const = any(c.type == "const" for c in node.children)
        const_kw = "const " if is_const else ""

        lines.append(f"{indent}{prefix}{const_kw}enum {name} {{")
        body = node.child_by_field_name("body")
        if body:
            for child in body.children:
                if child.type == "enum_assignment":
                    lines.append(f"{indent}  {_node_text(child, sb).strip()},")
                elif child.type == "property_identifier":
                    lines.append(f"{indent}  {_node_text(child, sb).strip()},")
        lines.append(f"{indent}}}")
        lines.append("")

    # ------------------------------------------------------------------
    # TS-only: namespace / module / ambient declarations
    # ------------------------------------------------------------------

    def _handle_namespace(
        self,
        node,
        sb: bytes,
        lines: list[str],
        include_bodies: bool,
        indent: str,
    ) -> None:
        text = _node_text(node, sb)
        first = text.splitlines()[0].rstrip()
        n_lines = _count_lines(node)

        # Small namespaces: include fully so the LLM sees the shape
        if n_lines <= 20:
            lines.append(indent + text.rstrip())
        else:
            lines.append(f"{indent}{first} {{")
            body = node.child_by_field_name("body")
            if body:
                self._ts_collect(body, sb, lines, include_bodies, indent + "  ")
            lines.append(indent + "}")
        lines.append("")