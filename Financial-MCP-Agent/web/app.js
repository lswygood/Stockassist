/**
 * StockAssist Web Client
 * 前端交互逻辑
 */

// Agent配置
const AGENT_CONFIG = {
    fundamental_analyst: {
        name: '基本面分析',
        description: '分析财务状况和盈利能力'
    },
    technical_analyst: {
        name: '技术分析',
        description: '分析价格趋势和技术指标'
    },
    value_analyst: {
        name: '估值分析',
        description: '分析估值水平和投资价值'
    },
    news_analyst: {
        name: '新闻分析',
        description: '分析新闻情感和市场风险'
    },
    summarizer: {
        name: '综合总结',
        description: '整合所有分析结果'
    }
};

// DOM元素
const modelSelect = document.getElementById('model-select');
const commandInput = document.getElementById('command-input');
const analyzeBtn = document.getElementById('analyze-btn');
const heroSection = document.getElementById('hero-section');
const resultsSection = document.getElementById('results-section');
const statusIndicator = document.getElementById('status-indicator');
const agentsContainer = document.getElementById('agents-container');
const summarySection = document.getElementById('summary-section');
const summaryContent = document.getElementById('summary-content');
const exportBtn = document.getElementById('export-btn');

// 状态管理
let isAnalyzing = false;
let currentEventSource = null;
let agentCards = {};
let currentReportPath = null;
let currentReportContent = null;

/**
 * 初始化
 */
async function init() {
    await loadModels();
    setupEventListeners();
}

/**
 * 加载可用模型
 */
async function loadModels() {
    try {
        const response = await fetch('/api/models');
        const data = await response.json();

        modelSelect.innerHTML = '';
        data.available.forEach(model => {
            const option = document.createElement('option');
            option.value = model.id;
            option.textContent = model.name;
            if (model.id === data.current) {
                option.selected = true;
            }
            modelSelect.appendChild(option);
        });
    } catch (error) {
        console.error('加载模型失败:', error);
        modelSelect.innerHTML = '<option value="">加载失败</option>';
    }
}

/**
 * 设置事件监听
 */
function setupEventListeners() {
    // 模型选择变化
    modelSelect.addEventListener('change', async (e) => {
        const model = e.target.value;
        try {
            const response = await fetch('/api/models', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ model })
            });

            const data = await response.json();
            if (data.success) {
                showNotification('模型已切换至: ' + model, 'success');
            } else {
                showNotification('模型切换失败: ' + data.error, 'error');
            }
        } catch (error) {
            console.error('切换模型失败:', error);
            showNotification('模型切换失败', 'error');
        }
    });

    // 分析按钮点击
    analyzeBtn.addEventListener('click', startAnalysis);

    // 回车键触发分析
    commandInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !isAnalyzing) {
            startAnalysis();
        }
    });

    // 导出按钮点击
    exportBtn.addEventListener('click', exportReport);
}

/**
 * 开始分析
 */
async function startAnalysis() {
    const command = commandInput.value.trim();

    if (!command) {
        showNotification('请输入分析指令', 'warning');
        return;
    }

    if (isAnalyzing) {
        return;
    }

    // 重置状态
    isAnalyzing = true;
    analyzeBtn.disabled = true;
    analyzeBtn.querySelector('.btn-text').textContent = '分析中...';

    // 显示结果区域，隐藏欢迎区域
    heroSection.style.display = 'none';
    resultsSection.style.display = 'block';

    // 重置容器
    agentsContainer.innerHTML = '';
    summarySection.style.display = 'none';
    statusIndicator.style.display = 'block';
    updateStatus('正在初始化分析...');

    agentCards = {};

    // 创建EventSource连接
    try {
        currentEventSource = new EventSource('/api/analyze');

        // 发送分析请求
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ command })
        });

        if (!response.ok) {
            throw new Error('分析请求失败');
        }

        // 处理流式响应
        const reader = response.body.getReader();
        const decoder = new TextDecoder();

        while (true) {
            const { done, value } = await reader.read();

            if (done) {
                break;
            }

            const text = decoder.decode(value);
            const lines = text.split('\n');

            for (const line of lines) {
                if (line.startsWith('data: ')) {
                    const data = JSON.parse(line.slice(6));
                    handleStreamEvent(data);
                }
            }
        }

    } catch (error) {
        console.error('分析失败:', error);
        showNotification('分析失败: ' + error.message, 'error');
        resetAnalysisState();
    }
}

/**
 * 处理流式事件
 */
function handleStreamEvent(data) {
    switch (data.type) {
        case 'agent_start':
            handleAgentStart(data);
            break;

        case 'agent_end':
            handleAgentEnd(data);
            break;

        case 'log':
            handleLog(data);
            break;

        case 'complete':
            handleComplete(data);
            break;

        case 'error':
            handleError(data);
            break;
    }
}

/**
 * 处理Agent开始
 */
function handleAgentStart(data) {
    const agentId = data.agent;
    const agentName = data.name;
    const config = AGENT_CONFIG[agentId] || {};

    updateStatus(`正在执行${agentName}...`);

    // 如果是总结agent，不创建卡片
    if (agentId === 'summarizer') {
        return;
    }

    // 创建Agent卡片
    const card = createAgentCard(agentId, agentName, config);
    agentsContainer.appendChild(card);
    agentCards[agentId] = card;
}

/**
 * 处理Agent结束
 */
function handleAgentEnd(data) {
    const agentId = data.agent;
    const content = data.content;

    if (agentId === 'summarizer') {
        // 保存报告内容和路径
        currentReportContent = content;
        currentReportPath = data.report_path;

        // 显示综合总结
        summarySection.style.display = 'block';
        summaryContent.innerHTML = marked.parse(content);
        statusIndicator.style.display = 'none';

        // 滚动到总结区域
        setTimeout(() => {
            summarySection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 300);
    } else {
        // 更新Agent卡片内容
        const card = agentCards[agentId];
        if (card) {
            const contentDiv = card.querySelector('.agent-content');
            const statusBadge = card.querySelector('.agent-status');

            // 使用marked.js渲染Markdown
            contentDiv.innerHTML = marked.parse(content);
            contentDiv.classList.remove('empty');
            statusBadge.textContent = '完成';
            statusBadge.style.background = '#d4edda';
            statusBadge.style.color = '#155724';
            card.classList.remove('loading');
        }
    }
}

/**
 * 处理日志
 */
function handleLog(data) {
    console.log('[LOG]', data.message);
}

/**
 * 处理完成
 */
function handleComplete(data) {
    if (data.success) {
        updateStatus('分析完成！');
        setTimeout(() => {
            statusIndicator.style.display = 'none';
        }, 2000);
    } else {
        showNotification('分析失败: ' + (data.error || '未知错误'), 'error');
    }

    resetAnalysisState();
}

/**
 * 处理错误
 */
function handleError(data) {
    console.error('[ERROR]', data.message);
    showNotification('错误: ' + data.message, 'error');
    resetAnalysisState();
}

/**
 * 创建Agent卡片
 */
function createAgentCard(agentId, agentName, config) {
    const card = document.createElement('div');
    card.className = 'agent-card loading';
    card.id = `agent-${agentId}`;

    card.innerHTML = `
        <div class="agent-header">
            <div class="agent-title">${agentName}</div>
            <div class="agent-status">分析中</div>
        </div>
        <div class="agent-content markdown-body empty">
            <div class="status-spinner"></div>
            <span style="margin-left: 0.75rem;">正在分析...</span>
        </div>
    `;

    return card;
}

/**
 * 导出报告
 */
function exportReport() {
    if (!currentReportContent) {
        showNotification('没有可导出的报告', 'warning');
        return;
    }

    // 创建Blob对象
    const blob = new Blob([currentReportContent], { type: 'text/markdown;charset=utf-8' });

    // 创建下载链接
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;

    // 生成文件名（使用时间戳）
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
    a.download = `股票分析报告_${timestamp}.md`;

    // 触发下载
    document.body.appendChild(a);
    a.click();

    // 清理
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    showNotification('报告已导出', 'success');
}

/**
 * 更新状态
 */
function updateStatus(message) {
    const statusText = statusIndicator.querySelector('.status-text');
    if (statusText) {
        statusText.textContent = message;
    }
}

/**
 * 重置分析状态
 */
function resetAnalysisState() {
    isAnalyzing = false;
    analyzeBtn.disabled = false;
    analyzeBtn.querySelector('.btn-text').textContent = '开始分析';

    if (currentEventSource) {
        currentEventSource.close();
        currentEventSource = null;
    }
}

/**
 * 显示通知
 */
function showNotification(message, type = 'info') {
    // 创建通知元素
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        background: white;
        border: 1px solid #E7E1D7;
        border-radius: 0.75rem;
        box-shadow: 0 4px 16px rgba(31, 36, 33, 0.16);
        z-index: 1000;
        animation: slideInRight 0.3s ease;
        max-width: 400px;
    `;

    const colors = {
        success: { bg: '#d4edda', color: '#155724', border: '#c3e6cb' },
        error: { bg: '#f8d7da', color: '#721c24', border: '#f5c6cb' },
        warning: { bg: '#fff3cd', color: '#856404', border: '#ffeaa7' },
        info: { bg: '#d1ecf1', color: '#0c5460', border: '#bee5eb' }
    };

    const style = colors[type] || colors.info;
    notification.style.background = style.bg;
    notification.style.color = style.color;
    notification.style.borderColor = style.border;

    notification.textContent = message;

    document.body.appendChild(notification);

    // 3秒后自动移除
    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.3s ease';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

// 添加动画样式
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }

    @keyframes slideOutRight {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', init);
