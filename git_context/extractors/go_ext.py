"""Tree-sitter based Go extractor."""

from __future__ import annotations

import re

from git_context.extractors.base import BaseExtractor


def _get_parser():
    try:
        import tree_sitter_go as ts_go
        from tree_sitter import Language, Parser
        return Parser(Language(ts_go.language()))
    except Exception:
        return None


def _node_text(node, src: bytes) -> str:
    return src[node.start_byte:node.end_byte].decode(errors="replace")


def _count_lines(node) -> int:
    return node.end_point[0] - node.start_point[0] + 1


class GoExtractor(BaseExtractor):

    def extract_signatures(self, source: str, filepath: str) -> str:
        parser = _get_parser()
        if parser is None:
            return self._fallback(source, filepath)

        src = source.encode("utf-8", errors="replace")
        tree = parser.parse(src)
        lines: list[str] = [f"// {filepath}", ""]
        self._collect(tree.root_node, src, lines, include_bodies=False)
        return "\n".join(lines).rstrip()

    def extract_full(self, source: str, filepath: str) -> str:
        parser = _get_parser()
        if parser is None:
            return source

        src = source.encode("utf-8", errors="replace")
        tree = parser.parse(src)
        lines: list[str] = [f"// {filepath}", ""]
        self._collect(tree.root_node, src, lines, include_bodies=True)
        return "\n".join(lines).rstrip()

    def _collect(self, root, src: bytes, lines: list[str], include_bodies: bool) -> None:
        for node in root.children:
            ntype = node.type
            text = _node_text(node, src)

            if ntype == "package_clause":
                lines.append(text.strip())

            elif ntype == "import_declaration":
                lines.append(text.strip())
                lines.append("")

            elif ntype in ("type_declaration",):
                if include_bodies and _count_lines(node) <= 20:
                    lines.append(text.rstrip())
                else:
                    lines.append(text.splitlines()[0].rstrip())
                lines.append("")

            elif ntype == "function_declaration":
                self._handle_func(node, src, lines, include_bodies)

            elif ntype == "method_declaration":
                self._handle_func(node, src, lines, include_bodies)

            elif ntype in ("const_declaration", "var_declaration"):
                lines.append(text.splitlines()[0].rstrip())

    def _handle_func(self, node, src: bytes, lines: list[str], include_bodies: bool) -> None:
        text = _node_text(node, src)
        n_lines = _count_lines(node)
        name_node = node.child_by_field_name("name")
        name = _node_text(name_node, src) if name_node else ""

        # Detect HTTP handlers by signature
        is_http_handler = "http.ResponseWriter" in text and "*http.Request" in text
        is_important = name in ("main", "init")

        if include_bodies and (n_lines <= 15 or is_important or is_http_handler):
            lines.append(text.rstrip())
        else:
            sig = text.splitlines()[0].rstrip()
            if not sig.endswith("{"):
                sig += " { ... }"
            else:
                sig = sig[:-1].rstrip() + " { ... }"
            lines.append(sig)
        lines.append("")

    def extract_imports(self, source: str) -> list[str]:
        imports = []
        # Single import
        for m in re.finditer(r'^import\s+"([^"]+)"', source, re.MULTILINE):
            imports.append(m.group(1))
        # Import block
        for m in re.finditer(r'"([^"]+)"', source):
            val = m.group(1)
            if "/" in val or "." in val:
                imports.append(val)
        return list(dict.fromkeys(imports))

    def _fallback(self, source: str, filepath: str) -> str:
        from git_context.extractors.generic_ext import GenericExtractor
        return GenericExtractor().extract_signatures(source, filepath)
