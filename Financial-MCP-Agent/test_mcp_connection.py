"""
测试MCP连接和工具调用
"""
import asyncio
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(__file__))

from src.tools.mcp_client import get_mcp_tools
from src.utils.logging_config import setup_logger

logger = setup_logger(__name__)

async def test_mcp_connection():
    """测试MCP连接和工具可用性"""
    print("=" * 80)
    print("测试MCP连接")
    print("=" * 80)

    try:
        # 1. 获取MCP工具
        print("\n1. 正在获取MCP工具...")
        tools = await get_mcp_tools()

        if not tools:
            print("❌ 错误：未能加载任何工具")
            return False

        print(f"✅ 成功加载 {len(tools)} 个工具")

        # 2. 列出所有工具
        print("\n2. 可用工具列表：")
        for i, tool in enumerate(tools, 1):
            print(f"   {i}. {tool.name}")
            if hasattr(tool, 'description'):
                print(f"      描述: {tool.description[:100]}...")

        # 3. 测试一个简单的工具调用
        print("\n3. 测试工具调用...")

        # 查找获取股票基本信息的工具
        basic_info_tool = None
        for tool in tools:
            if 'stock_basic' in tool.name.lower() or 'basic_info' in tool.name.lower():
                basic_info_tool = tool
                break

        if basic_info_tool:
            print(f"   尝试调用工具: {basic_info_tool.name}")
            try:
                # 测试获取茅台的基本信息
                result = await basic_info_tool.ainvoke({"code": "sh.600519"})
                print(f"   ✅ 工具调用成功")
                print(f"   返回结果: {str(result)[:200]}...")
            except Exception as e:
                print(f"   ❌ 工具调用失败: {e}")
        else:
            print("   ⚠️  未找到基本信息工具，跳过测试")

        print("\n" + "=" * 80)
        print("✅ MCP连接测试完成")
        print("=" * 80)
        return True

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_mcp_connection())
    sys.exit(0 if success else 1)
