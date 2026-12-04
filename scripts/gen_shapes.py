#!/usr/bin/env python3
"""Registry kodundan API yanıt şekillerini çıkarır (AST, çalıştırmadan).

Neden: yayımlanan sayfadaki JSON örnekleri bir kez elle yazıldı ve alan adları
koddan saptı (`to_size`, `path`, `status`). Bu betik şekilleri doğrudan
`return {...}` ifadelerinden okur; sayfa kontrolü de bu dosyaya bakar. Böylece
"doküman koda uyuyor mu" sorusu bir insanın dikkatine değil, bir komuta bağlıdır.

Kullanım:
    scripts/gen_shapes.py --registry ../agentic-framework --out assets/api-shapes.json
"""

from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path

# Hangi modüldeki hangi fonksiyonlar sözleşme sayılıyor.
TARGETS = {
    "transparency": [
        "src/agent_registry/service/transparency.py",
        ["root", "proof", "consistency"],
    ],
    "resolve": [
        "src/agent_registry/service/resolve.py",
        ["resolve", "drain", "attest"],
    ],
}


def _dict_keys(node: ast.Dict) -> list[str]:
    keys: list[str] = []
    for key in node.keys:
        if isinstance(key, ast.Constant) and isinstance(key.value, str):
            keys.append(key.value)
    return keys


def _expansions(node: ast.Dict) -> list[str]:
    """`**root()` gibi yayılımların fonksiyon adlarını döndürür.

    Yalnızca anahtarı olmayan (yayılım) girişler sayılır; `"grant": issue_grant(...)`
    gibi sıradan çağrılar genişletme değildir.
    """
    names: list[str] = []
    for key, value in zip(node.keys, node.values, strict=False):
        if key is None and isinstance(value, ast.Call) and isinstance(value.func, ast.Name):
            names.append(value.func.id)
    return names


def _best_return_dict(func: ast.FunctionDef | ast.AsyncFunctionDef) -> ast.Dict | None:
    """Fonksiyonun en zengin `return {...}` sözlüğü (başarı yolu)."""
    candidates: list[ast.Dict] = []
    for node in ast.walk(func):
        if isinstance(node, ast.Return) and isinstance(node.value, ast.Dict):
            candidates.append(node.value)
    if not candidates:
        return None
    return max(candidates, key=lambda d: len(_dict_keys(d)))


def _module_shapes(path: Path) -> dict[str, dict]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    functions = {
        node.name: node for node in tree.body if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
    }
    shapes: dict[str, dict] = {}
    for name, func in functions.items():
        node = _best_return_dict(func)
        if node is None:
            continue
        keys = _dict_keys(node)
        expanded: list[str] = []
        for expansion in _expansions(node):
            inner = functions.get(expansion)
            if inner is None:
                continue
            inner_node = _best_return_dict(inner)
            if inner_node is not None:
                expanded.extend(_dict_keys(inner_node))
        shapes[name] = {"keys": sorted(set(keys) | set(expanded))}
    return shapes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", required=True, type=Path, help="agent-registry checkout")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    payload: dict[str, object] = {"source": "agent-registry", "shapes": {}}
    for prefix, (relative, wanted) in TARGETS.items():
        path = args.registry / relative
        if not path.exists():
            parser.error(f"bulunamadı: {path}")
        shapes = _module_shapes(path)
        for name in wanted:
            if name not in shapes:
                parser.error(f"{relative}: '{name}' içinde return {{...}} bulunamadı")
            shapes_map: dict[str, dict] = payload["shapes"]  # type: ignore[assignment]
            shapes_map[f"{prefix}.{name}"] = shapes[name]

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{len(payload['shapes'])} şekil yazıldı → {args.out}")
    for name, shape in sorted(payload["shapes"].items()):  # type: ignore[union-attr]
        print(f"  {name}: {', '.join(shape['keys'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
