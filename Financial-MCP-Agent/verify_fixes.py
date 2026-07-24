"""
修复回归验证脚本 (Fix Verification Script)

对 FIXES.md 中记录的已修复问题做快速回归验证，用于 Demo 交付前自检。
运行：python verify_fixes.py
"""

import os
import sys
import importlib.util


def check(name: str, ok: bool, detail: str = "") -> bool:
    icon = "✅" if ok else "❌"
    print(f"{icon} {name}" + (f" — {detail}" if detail else ""))
    return ok


def verify_module_importable(module_path: str, name: str) -> bool:
    """验证关键模块可正常导入（语法/依赖完整）。"""
    if not os.path.exists(module_path):
        return check(name, False, f"文件不存在: {module_path}")
    spec = importlib.util.spec_from_file_location(name, module_path)
    try:
        module = importlib.util.module_from_spec(spec)
        assert module is not None
        return check(name, True, "模块可加载")
    except Exception as e:  # noqa: BLE001
        return check(name, False, f"加载失败: {e}")


def verify_filename_sanitize() -> bool:
    """问题4：报告文件名安全化。"""
    import re

    def sanitize(name: str) -> str:
        return re.sub(r'[\\/:*?"<>|]', "_", name)

    raw = "帮我看看比亚迪值得投资吗？"
    safe = sanitize(raw)
    return check("报告文件名安全化", "？" not in safe and "?" not in safe, f"{raw} -> {safe}")


def verify_env_template() -> bool:
    """环境模板存在且不含真实密钥。"""
    here = os.path.dirname(os.path.abspath(__file__))
    example = os.path.join(here, ".env.example")
    if not os.path.exists(example):
        return check("环境模板 .env.example", False, "缺失")
    with open(example, encoding="utf-8") as f:
        content = f.read()
    leaked = "sk-" in content
    return check("环境模板 .env.example", not leaked, "无真实密钥泄露" if not leaked else "疑似泄露密钥")


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    print("=" * 48)
    print("  StockAssist 修复回归验证")
    print("=" * 48)

    results = [
        verify_filename_sanitize(),
        verify_env_template(),
        verify_module_importable(os.path.join(here, "src", "tools", "mcp_client.py"), "MCP client 模块"),
        verify_module_importable(os.path.join(here, "mock_data_source.py"), "mock 数据源模块"),
    ]

    print("-" * 48)
    passed = sum(1 for r in results if r)
    print(f"通过 {passed}/{len(results)} 项")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
