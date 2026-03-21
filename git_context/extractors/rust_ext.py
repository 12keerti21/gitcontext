"""Tree-sitter based Rust extractor."""

from __future__ import annotations

import re

from git_context.extractors.base import BaseExtractor


def _get_parser():
    try:
        import tree_sitter_rust as ts_rust
        from tree_sitter import Language, Parser
        return Parser(Language(ts_rust.language()))
    except Exception:
        return None


def _node_text(node, src: bytes) -> str:
    return src[node.start_byte:node.end_byte].decode(errors="replace")


def _count_lines(node) -> int:
    return node.end_point[0] - node.start_point[0] + 1


class RustExtractor(BaseExtractor):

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

    def _collect(self, root, src: bytes, lines: list[str], include_bodies: bool, indent: str = "") -> None:
        for node in root.children:
            ntype = node.type
            text = _node_text(node, src)

            if ntype == "use_declaration":
                lines.append(f"{indent}{text.strip()}")

            elif ntype in ("struct_item", "enum_item", "trait_item", "type_item"):
                first = text.splitlines()[0].rstrip()
                if include_bodies and _count_lines(node) <= 20:
                    lines.append(f"{indent}{text.rstrip()}")
                else:
                    lines.append(f"{indent}{first} {{ ... }}")
                lines.append("")

            elif ntype == "impl_item":
                header = _node_text(node, src).splitlines()[0].rstrip()
                lines.append(f"{indent}{header} {{")
                body = node.child_by_field_name("body")
                if body:
                    for child in body.children:
                        if child.type == "function_item":
                            self._handle_fn(child, src, lines, include_bodies, indent + "    ")
                lines.append(f"{indent}}}")
                lines.append("")

            elif ntype == "function_item":
                self._handle_fn(node, src, lines, include_bodies, indent)

            elif ntype in ("const_item", "static_item", "macro_definition"):
                first = text.splitlines()[0].rstrip()
                lines.append(f"{indent}{first}")

            elif ntype == "attribute_item":
                lines.append(f"{indent}{text.strip()}")

            elif ntype == "line_comment":
                pass  # skip standalone comments

    def _handle_fn(self, node, src: bytes, lines: list[str], include_bodies: bool, indent: str) -> None:
        text = _node_text(node, src)
        n_lines = _count_lines(node)

        # Check for #[test] in preceding siblings
        is_test = False
        parent = node.parent
        if parent:
            children = list(parent.children)
            idx = children.index(node)
            for c in children[max(0, idx - 3):idx]:
                if c.type == "attribute_item" and "test" in _node_text(c, src):
                    is_test = True

        name_node = node.child_by_field_name("name")
        name = _node_text(name_node, src) if name_node else ""

        include = include_bodies and (n_lines <= 15 or name == "main" or is_test)

        if include:
            lines.append(f"{indent}{text.rstrip()}")
        else:
            # Just the signature line
            sig = text.splitlines()[0].rstrip()
            if not sig.endswith("{"):
                sig += " { ... }"
            else:
                sig = sig[:-1].rstrip() + " { ... }"
            lines.append(f"{indent}{sig}")
        lines.append("")

    def extract_imports(self, source: str) -> list[str]:
        imports = []
        for m in re.finditer(r"^use\s+([^;{]+)", source, re.MULTILINE):
            raw = m.group(1).strip()
            imports.append(raw)
        return list(dict.fromkeys(imports))

    def _fallback(self, source: str, filepath: str) -> str:
        from git_context.extractors.generic_ext import GenericExtractor
        return GenericExtractor().extract_signatures(source, filepath)
