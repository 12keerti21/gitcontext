"""Tree-sitter based Java extractor."""

from __future__ import annotations

import re

from git_context.extractors.base import BaseExtractor

SPRING_ANNOTATIONS = {
    "@GetMapping", "@PostMapping", "@PutMapping", "@DeleteMapping",
    "@PatchMapping", "@RequestMapping", "@RestController", "@Controller",
}


def _get_parser():
    try:
        import tree_sitter_java as ts_java
        from tree_sitter import Language, Parser
        return Parser(Language(ts_java.language()))
    except Exception:
        return None


def _node_text(node, src: bytes) -> str:
    return src[node.start_byte:node.end_byte].decode(errors="replace")


def _count_lines(node) -> int:
    return node.end_point[0] - node.start_point[0] + 1


class JavaExtractor(BaseExtractor):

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

            if ntype == "package_declaration":
                lines.append(text.strip())

            elif ntype == "import_declaration":
                lines.append(text.strip())

            elif ntype in (
                "class_declaration", "interface_declaration",
                "enum_declaration", "annotation_type_declaration",
                "record_declaration",
            ):
                self._handle_type(node, src, lines, include_bodies, indent)

    def _handle_type(self, node, src: bytes, lines: list[str], include_bodies: bool, indent: str) -> None:
        text = _node_text(node, src)
        header = text.splitlines()[0].rstrip()
        lines.append(f"{indent}{header}")
        lines.append(f"{indent}  // fields & methods:")

        body = node.child_by_field_name("body")
        if body:
            pending_annotations: list[str] = []
            for child in body.children:
                ct = child.type
                child_text = _node_text(child, src)

                if ct == "annotation":
                    pending_annotations.append(child_text.strip())
                elif ct in (
                    "method_declaration", "constructor_declaration",
                    "generic_method_declaration",
                ):
                    annots = pending_annotations[:]
                    pending_annotations.clear()
                    self._handle_method(child, src, lines, include_bodies, indent + "  ", annots)
                elif ct == "field_declaration":
                    pending_annotations.clear()
                    lines.append(f"{indent}  {child_text.strip()}")
                elif ct in ("class_declaration", "interface_declaration", "enum_declaration"):
                    pending_annotations.clear()
                    self._handle_type(child, src, lines, include_bodies, indent + "  ")
                else:
                    pending_annotations.clear()

        lines.append(f"{indent}}}")
        lines.append("")

    def _handle_method(
        self,
        node,
        src: bytes,
        lines: list[str],
        include_bodies: bool,
        indent: str,
        annotations: list[str],
    ) -> None:
        text = _node_text(node, src)
        n_lines = _count_lines(node)
        sig = text.splitlines()[0].rstrip()
        name_node = node.child_by_field_name("name")
        name = _node_text(name_node, src) if name_node else ""

        is_spring = any(
            any(sa in ann for sa in SPRING_ANNOTATIONS)
            for ann in annotations
        )
        is_main = name == "main"

        for ann in annotations:
            lines.append(f"{indent}{ann}")

        if include_bodies and (n_lines <= 15 or is_main or is_spring):
            lines.append(f"{indent}{text.rstrip()}")
        else:
            if not sig.endswith("{"):
                lines.append(f"{indent}{sig} {{ ... }}")
            else:
                lines.append(f"{indent}{sig[:-1].rstrip()} {{ ... }}")

    def extract_imports(self, source: str) -> list[str]:
        imports = []
        for m in re.finditer(r"^import\s+(?:static\s+)?([\w.]+(?:\.\*)?)\s*;", source, re.MULTILINE):
            raw = m.group(1)
            # Strip trailing .*
            if raw.endswith(".*"):
                raw = raw[:-2]
            imports.append(raw)
        return list(dict.fromkeys(imports))

    def _fallback(self, source: str, filepath: str) -> str:
        from git_context.extractors.generic_ext import GenericExtractor
        return GenericExtractor().extract_signatures(source, filepath)
