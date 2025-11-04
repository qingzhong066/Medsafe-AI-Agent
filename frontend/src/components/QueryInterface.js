import React, { useState, useEffect, useContext } from 'react';
import {
  Card,
  Input,
  Button,
  Alert,
  Spin,
  Typography,
  Space,
  Divider,
  message,
} from 'antd';
import {
  SearchOutlined,
  WarningOutlined,
  LoadingOutlined,
  FileTextOutlined,
} from '@ant-design/icons';
import ReactMarkdown from 'react-markdown';
import { LanguageContext } from '../App';
import ReferencesSidebar from './ReferencesSidebar';

const { TextArea } = Input;
const { Title, Text } = Typography;

const API_BASE_URL = 'http://localhost:8000';

function QueryInterface() {
  const { t } = useContext(LanguageContext);
  const [query, setQuery] = useState('');
  const [answer, setAnswer] = useState('');
  const [reasoning, setReasoning] = useState('');
  const [loading, setLoading] = useState(false);
  // 固定配置：不显示推理过程，启用反思
  const showReasoning = false;
  const enableReflection = true;
  const [references, setReferences] = useState([]);
  const [isReferencesDrawerOpen, setIsReferencesDrawerOpen] = useState(false);
  const [highlightedReference, setHighlightedReference] = useState(null);

  // 监听示例选择事件
  useEffect(() => {
    const handleSelectExample = (e) => {
      setQuery(e.detail);
    };
    window.addEventListener('selectExample', handleSelectExample);
    return () => window.removeEventListener('selectExample', handleSelectExample);
  }, []);

  const handleQuery = async () => {
    if (!query.trim()) {
      message.warning(t.enterQuery);
      return;
    }

    setLoading(true);
    setAnswer('');
    setReasoning('');
    setReferences([]);

    try {
      // 使用 fetch 进行流式请求
      const response = await fetch(`${API_BASE_URL}/api/query_stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: query.trim(),
          show_reasoning: showReasoning,
          enable_reflection: enableReflection,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop(); // 保留最后一个不完整的行

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = JSON.parse(line.slice(6));
            console.log('收到数据:', data);

            switch (data.type) {
              case 'reasoning_start':
                console.log('推理过程开始');
                break;

              case 'reasoning':
                console.log('推理内容:', data.content);
                setReasoning(prev => {
                  const newValue = prev + data.content;
                  console.log('推理状态更新:', newValue.length, '字符');
                  return newValue;
                });
                break;

              case 'reasoning_end':
                console.log('推理过程结束');
                break;

              case 'answer_start':
                console.log('答案开始');
                break;

              case 'answer':
                setAnswer(prev => prev + data.content);
                break;

              case 'answer_end':
                console.log('答案结束');
                break;

              case 'references':
                console.log('收到引用:', data.content);
                setReferences(data.content || []);
                break;

              case 'done':
                console.log('查询完成');
                message.success(t.analysisComplete);
                setLoading(false);
                break;

              case 'error':
                throw new Error(data.content);

              default:
                console.warn('未知的数据类型:', data.type);
                break;
            }
          }
        }
      }
    } catch (error) {
      console.error('Query error:', error);
      message.error(error.message || t.ensureBackend);
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.ctrlKey && e.key === 'Enter') {
      handleQuery();
    }
  };

  // 自定义渲染器，为引用标志添加样式
  const renderMarkdown = (text) => {
    if (!text || typeof text !== 'string') {
      return text;
    }

    // 匹配引用标志 [1], [2], [3] 等
    const referenceRegex = /\[(\d+)\]/g;

    const parts = text.split(referenceRegex);
    const elements = [];

    for (let i = 0; i < parts.length; i++) {
      if (i % 2 === 0) {
        // 普通文本
        if (parts[i]) {
          elements.push(parts[i]);
        }
      } else {
        // 引用标志
        const refNumber = parseInt(parts[i]);
        if (refNumber >= 1 && refNumber <= references.length) {
          elements.push(
            <span
              key={`ref-${i}-${refNumber}`}
              style={{
                color: '#1976D2',
                fontWeight: 600,
                padding: '2px 6px',
                borderRadius: '6px',
                backgroundColor: 'rgba(66, 165, 245, 0.15)',
                margin: '0 2px',
                border: '1px solid rgba(66, 165, 245, 0.3)',
              }}
            >
              [{refNumber}]
            </span>
          );
        } else {
          elements.push(`[${refNumber}]`);
        }
      }
    }

    return elements;
  };

  // 递归处理React元素，查找并替换文本中的引用标志
  const processChildren = (children) => {
    if (typeof children === 'string') {
      return renderMarkdown(children);
    }
    
    if (Array.isArray(children)) {
      return children.map((child, index) => {
        if (typeof child === 'string') {
          return renderMarkdown(child);
        }
        if (React.isValidElement(child)) {
          return React.cloneElement(child, {
            key: child.key || index,
            children: processChildren(child.props.children)
          });
        }
        return child;
      });
    }
    
    if (React.isValidElement(children)) {
      return React.cloneElement(children, {
        children: processChildren(children.props.children)
      });
    }
    
    return children;
  };

  return (
    <div style={{ width: '100%', minHeight: 'calc(100vh - 88px)' }}>
      <Space direction="vertical" size="large" style={{ width: '100%' }}>
          {/* 免责声明 */}
          <Alert
            message={t.importantNotice}
            description={t.disclaimer}
            type="warning"
            icon={<WarningOutlined />}
            showIcon
            style={{ borderRadius: '12px' }}
          />

      {/* 查询输入区 */}
      <Card style={{ borderRadius: '16px' }} bodyStyle={{ padding: '32px' }}>
        <Space direction="vertical" size="large" style={{ width: '100%' }}>
          <div>
            <Title level={4} style={{ marginBottom: '16px', color: '#172B4D' }}>
              {t.queryTitle}
            </Title>
            <TextArea
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder={t.queryPlaceholder}
              rows={6}
              size="large"
              style={{ fontSize: '15px' }}
            />
          </div>

          {/* 查询按钮 */}
          <Button
            type="primary"
            icon={<SearchOutlined />}
            size="large"
            onClick={handleQuery}
            loading={loading}
            disabled={!query.trim()}
            block
            style={{
              height: '52px',
              fontSize: '16px',
              fontWeight: 500,
            }}
          >
            {loading ? t.analyzing : t.analyzeButton}
          </Button>
        </Space>
      </Card>

      {/* 加载状态 */}
      {loading && (
        <Card style={{ borderRadius: '16px' }} bodyStyle={{ padding: '64px 32px', textAlign: 'center' }}>
          <Space direction="vertical" size="large">
            <Spin
              indicator={<LoadingOutlined style={{ fontSize: 56, color: '#42A5F5' }} spin />}
            />
            <div>
              <Title level={4} style={{ color: '#172B4D', marginBottom: '8px' }}>
                {t.analyzingTitle}
              </Title>
              <Text type="secondary" style={{ fontSize: '14px' }}>
                {t.analyzingDesc}
              </Text>
            </div>
          </Space>
        </Card>
      )}

      {/* 实时推理过程显示（查询进行中时） */}
      {loading && reasoning && showReasoning && (
        <Card
          style={{ borderRadius: '16px', marginTop: '16px' }}
          bodyStyle={{ padding: '32px' }}
        >
          <Title level={4} style={{ color: '#1976D2', marginBottom: '16px' }}>
            💭 {t.reasoningProcess}
          </Title>
          <Card
            size="small"
            style={{
              background: '#f0f7ff',
              border: '1px solid #91caff',
              borderRadius: '8px',
              maxHeight: '400px',
              overflowY: 'auto'
            }}
            bodyStyle={{ padding: '20px' }}
          >
            <Text style={{ whiteSpace: 'pre-wrap', fontSize: '14px', color: '#1a1a1a', lineHeight: '1.8' }}>
              {reasoning}
            </Text>
          </Card>
        </Card>
      )}

      {/* 答案显示区 */}
      {answer && !loading && (
        <Card style={{ borderRadius: '16px' }} bodyStyle={{ padding: '32px' }}>
          <Space direction="vertical" size="large" style={{ width: '100%' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <Title level={2} style={{ margin: 0, color: '#172B4D' }}>
                {t.aiResult}
              </Title>
              {references.length > 0 && (
                <Button
                  type="primary"
                  icon={<FileTextOutlined />}
                  onClick={() => setIsReferencesDrawerOpen(true)}
                  style={{ height: '40px' }}
                >
                  {t.viewReferences} ({references.length})
                </Button>
              )}
            </div>

            <Divider />

            {/* 推理过程显示 */}
            {reasoning && showReasoning && (
              <div>
                <Title level={4} style={{ color: '#1976D2', marginBottom: '16px' }}>
                  {t.reasoningProcess}
                </Title>
                <Card
                  size="small"
                  style={{
                    background: '#fafafa',
                    border: '1px solid #e8e8e8',
                    borderRadius: '8px',
                  }}
                  bodyStyle={{ padding: '20px' }}
                >
                  <Text style={{ whiteSpace: 'pre-wrap', fontSize: '14px', color: '#1a1a1a' }}>
                    {reasoning}
                  </Text>
                </Card>
                <Divider />
              </div>
            )}

            {/* 答案内容 */}
            <div
              style={{
                background: '#fafafa',
                padding: '24px',
                borderRadius: '8px',
                fontSize: '15px',
                lineHeight: '1.8',
                color: '#1a1a1a',
                border: '1px solid #e8e8e8'
              }}
            >
              <ReactMarkdown
                components={{
                  // 自定义段落渲染，支持引用标志点击
                  p: ({ children }) => {
                    return <div>{processChildren(children)}</div>;
                  },
                  // 自定义列表项渲染
                  li: ({ children }) => {
                    return <div>{processChildren(children)}</div>;
                  },
                  // 自定义文本渲染
                  text: ({ children }) => {
                    return processChildren(children);
                  },
                  // 自定义强调文本渲染
                  strong: ({ children }) => {
                    return <strong>{processChildren(children)}</strong>;
                  },
                  // 自定义斜体文本渲染
                  em: ({ children }) => {
                    return <em>{processChildren(children)}</em>;
                  },
                  // 自定义标题渲染
                  h1: ({ children }) => {
                    return <h1>{processChildren(children)}</h1>;
                  },
                  h2: ({ children }) => {
                    return <h2>{processChildren(children)}</h2>;
                  },
                  h3: ({ children }) => {
                    return <h3>{processChildren(children)}</h3>;
                  }
                }}
              >
                {answer}
              </ReactMarkdown>
            </div>

          </Space>
        </Card>
      )}

      {/* 引用侧边栏 */}
      <ReferencesSidebar
        references={references}
        isOpen={isReferencesDrawerOpen}
        onClose={() => setIsReferencesDrawerOpen(false)}
        highlightedReference={highlightedReference}
        onHighlightChange={setHighlightedReference}
      />
        </Space>
    </div>
  );
}

export default QueryInterface;