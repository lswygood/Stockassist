"""
StockAssist Web Server
提供Web界面的后端API服务
"""

from flask import Flask, request, jsonify, Response, send_from_directory
from flask_cors import CORS
import os
import re
import subprocess
import json
import asyncio
from datetime import datetime
from pathlib import Path
import threading
import queue

app = Flask(__name__, static_folder='web', static_url_path='')
CORS(app)

# 项目根目录
PROJECT_ROOT = Path(__file__).parent
ENV_FILE = PROJECT_ROOT / ".env"
MAIN_PY = PROJECT_ROOT / "src" / "main.py"

# Agent 名称映射
AGENT_NAMES = {
    "fundamental_analyst": "基本面分析",
    "technical_analyst": "技术分析",
    "value_analyst": "估值分析",
    "news_analyst": "新闻分析",
    "summarizer": "综合总结"
}


def read_env_file():
    """读取.env文件内容"""
    if not ENV_FILE.exists():
        return {}

    with open(ENV_FILE, 'r', encoding='utf-8') as f:
        content = f.read()

    # 解析环境变量
    env_vars = {}
    for line in content.split('\n'):
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            env_vars[key.strip()] = value.strip().strip('"')

    return env_vars


def update_env_model(model_name):
    """更新.env文件中的模型配置"""
    if not ENV_FILE.exists():
        return False

    with open(ENV_FILE, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # 更新OPENAI_COMPATIBLE_MODEL字段
    updated = False
    for i, line in enumerate(lines):
        if line.strip().startswith('OPENAI_COMPATIBLE_MODEL='):
            lines[i] = f'OPENAI_COMPATIBLE_MODEL="{model_name}"\n'
            updated = True
            break

    if updated:
        with open(ENV_FILE, 'w', encoding='utf-8') as f:
            f.writelines(lines)

    return updated


@app.route('/')
def index():
    """返回主页面"""
    return send_from_directory('web', 'index.html')


@app.route('/api/models', methods=['GET'])
def get_models():
    """获取当前配置的模型"""
    env_vars = read_env_file()
    current_model = env_vars.get('OPENAI_COMPATIBLE_MODEL', 'deepseek-v4-pro')

    # 可用模型列表
    available_models = [
        {"id": "gpt-5.5", "name": "GPT-5.5"},
        {"id": "gpt-5.6", "name": "GPT-5.6"},
        {"id": "deepseek-v4-pro", "name": "DeepSeek V4 Pro"},
        {"id": "deepseek-v3.2", "name": "DeepSeek V3.2"},
        {"id": "claude-fable-5", "name": "Claude fable 5"},
        {"id": "claude-sonnet-5", "name": "Claude Sonnet 5"},
        {"id": "claude-opus-4-8", "name": "Claude opus 4.8"},
    ]

    return jsonify({
        'current': current_model,
        'available': available_models
    })


@app.route('/api/models', methods=['POST'])
def update_model():
    """更新模型配置"""
    data = request.json
    model_name = data.get('model')

    if not model_name:
        return jsonify({'success': False, 'error': '模型名称不能为空'}), 400

    success = update_env_model(model_name)

    if success:
        return jsonify({'success': True, 'model': model_name})
    else:
        return jsonify({'success': False, 'error': '更新失败'}), 500


@app.route('/api/analyze', methods=['POST'])
def analyze():
    """执行股票分析"""
    data = request.json
    command = data.get('command', '')

    if not command:
        return jsonify({'success': False, 'error': '命令不能为空'}), 400

    def generate():
        """生成器函数，流式返回分析结果"""
        try:
            # 构建命令，使用-m参数来避免模块导入问题
            cmd = [
                'python3',
                '-m',
                'src.main',
                '--command',
                command
            ]

            # 启动子进程
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                universal_newlines=True,
                cwd=str(PROJECT_ROOT),
                env={**os.environ, 'PYTHONPATH': str(PROJECT_ROOT)}
            )

            agent_contents = {
                'fundamental_analyst': [],
                'technical_analyst': [],
                'value_analyst': [],
                'news_analyst': []
            }
            current_agent = None
            in_agent_output = False

            # 实时读取输出
            for line in iter(process.stdout.readline, ''):
                if not line:
                    break

                line = line.strip()

                # 检测Agent开始标记（从日志中识别）
                if 'FUNDAMENTALAGENT:' in line:
                    if current_agent and current_agent != 'fundamental_analyst':
                        # 发送上一个agent的结果
                        yield f"data: {json.dumps({'type': 'agent_end', 'agent': current_agent, 'content': '\n'.join(agent_contents[current_agent])}, ensure_ascii=False)}\n\n"
                    current_agent = 'fundamental_analyst'
                    in_agent_output = True
                    yield f"data: {json.dumps({'type': 'agent_start', 'agent': current_agent, 'name': AGENT_NAMES.get(current_agent)}, ensure_ascii=False)}\n\n"
                    # 提取agent输出的内容（去掉前缀）
                    content = line.replace('FUNDAMENTALAGENT:', '').strip()
                    if content:
                        agent_contents[current_agent].append(content)
                    continue

                elif 'TECHNICALAGENT:' in line:
                    if current_agent and current_agent != 'technical_analyst':
                        yield f"data: {json.dumps({'type': 'agent_end', 'agent': current_agent, 'content': '\n'.join(agent_contents[current_agent])}, ensure_ascii=False)}\n\n"
                    current_agent = 'technical_analyst'
                    in_agent_output = True
                    yield f"data: {json.dumps({'type': 'agent_start', 'agent': current_agent, 'name': AGENT_NAMES.get(current_agent)}, ensure_ascii=False)}\n\n"
                    content = line.replace('TECHNICALAGENT:', '').strip()
                    if content:
                        agent_contents[current_agent].append(content)
                    continue

                elif 'VALUEAGENT:' in line:
                    if current_agent and current_agent != 'value_analyst':
                        yield f"data: {json.dumps({'type': 'agent_end', 'agent': current_agent, 'content': '\n'.join(agent_contents[current_agent])}, ensure_ascii=False)}\n\n"
                    current_agent = 'value_analyst'
                    in_agent_output = True
                    yield f"data: {json.dumps({'type': 'agent_start', 'agent': current_agent, 'name': AGENT_NAMES.get(current_agent)}, ensure_ascii=False)}\n\n"
                    content = line.replace('VALUEAGENT:', '').strip()
                    if content:
                        agent_contents[current_agent].append(content)
                    continue

                elif 'NEWSAGENT:' in line:
                    if current_agent and current_agent != 'news_analyst':
                        yield f"data: {json.dumps({'type': 'agent_end', 'agent': current_agent, 'content': '\n'.join(agent_contents[current_agent])}, ensure_ascii=False)}\n\n"
                    current_agent = 'news_analyst'
                    in_agent_output = True
                    yield f"data: {json.dumps({'type': 'agent_start', 'agent': current_agent, 'name': AGENT_NAMES.get(current_agent)}, ensure_ascii=False)}\n\n"
                    content = line.replace('NEWSAGENT:', '').strip()
                    if content:
                        agent_contents[current_agent].append(content)
                    continue

                # 检测报告保存路径
                elif '报告已保存到' in line:
                    # 先发送最后一个agent的结果
                    if current_agent and agent_contents[current_agent]:
                        yield f"data: {json.dumps({'type': 'agent_end', 'agent': current_agent, 'content': '\n'.join(agent_contents[current_agent])}, ensure_ascii=False)}\n\n"

                    # 提取报告路径
                    match = re.search(r'报告已保存到:\s*(.+)', line)
                    if match:
                        report_path = match.group(1).strip()
                        # 读取报告内容
                        try:
                            with open(report_path, 'r', encoding='utf-8') as f:
                                report_content = f.read()
                            yield f"data: {json.dumps({'type': 'agent_start', 'agent': 'summarizer', 'name': '综合总结'}, ensure_ascii=False)}\n\n"
                            yield f"data: {json.dumps({'type': 'agent_end', 'agent': 'summarizer', 'content': report_content, 'report_path': report_path}, ensure_ascii=False)}\n\n"
                        except Exception as e:
                            yield f"data: {json.dumps({'type': 'error', 'message': f'读取报告失败: {str(e)}'}, ensure_ascii=False)}\n\n"

                # 收集当前agent的输出
                elif current_agent and in_agent_output and line:
                    # 过滤系统日志
                    if not any(x in line for x in ['INFO', 'WARNING', 'ERROR', 'DEBUG', '正在执行', '正在开始', '这可能需要', '分析完成']):
                        agent_contents[current_agent].append(line)

                # 发送进度日志
                yield f"data: {json.dumps({'type': 'log', 'message': line}, ensure_ascii=False)}\n\n"

            # 等待进程结束
            process.wait()

            # 发送完成信号
            if process.returncode == 0:
                yield f"data: {json.dumps({'type': 'complete', 'success': True}, ensure_ascii=False)}\n\n"
            else:
                stderr = process.stderr.read()
                yield f"data: {json.dumps({'type': 'complete', 'success': False, 'error': stderr}, ensure_ascii=False)}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)}, ensure_ascii=False)}\n\n"

    return Response(generate(), mimetype='text/event-stream')


if __name__ == '__main__':
    # 创建web目录（如果不存在）
    web_dir = PROJECT_ROOT / 'web'
    web_dir.mkdir(exist_ok=True)

    print("=" * 80)
    print("StockAssist Web Server")
    print("=" * 80)
    print(f"Server running at: http://localhost:8080")
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Environment file: {ENV_FILE}")
    print("=" * 80)

    app.run(host='0.0.0.0', port=8080, debug=True, threaded=True)
