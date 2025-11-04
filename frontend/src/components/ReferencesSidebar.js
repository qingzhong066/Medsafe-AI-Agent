import React, { useContext } from 'react';
import {
  Drawer,
  Card,
  Typography,
  Badge,
  Divider,
  Button,
  Space,
  Tooltip,
  Tag,
} from 'antd';
import {
  LinkOutlined,
  FileTextOutlined,
  CloseOutlined,
  DownOutlined,
  UpOutlined,
} from '@ant-design/icons';
import { LanguageContext } from '../App';

const { Text, Paragraph } = Typography;

function ReferenceCard({ reference, index, isHighlighted, onHighlight }) {
  const [expanded, setExpanded] = React.useState(false);

  // 当高亮时自动展开
  React.useEffect(() => {
    if (isHighlighted) {
      setExpanded(true);
    }
  }, [isHighlighted]);

  return (
    <Card
      size="small"
      style={{
        marginBottom: '12px',
        backgroundColor: isHighlighted ? '#E3F2FD' : '#FFFFFF',
        borderColor: isHighlighted ? '#42A5F5' : '#DFE1E6',
        borderWidth: isHighlighted ? '2px' : '1px',
        borderRadius: '12px',
        cursor: 'pointer',
        transition: 'all 0.3s ease',
        boxShadow: isHighlighted ? '0 4px 12px rgba(66, 165, 245, 0.2)' : '0 2px 8px rgba(0, 0, 0, 0.04)',
      }}
      onClick={() => onHighlight && onHighlight(index)}
      hoverable
    >
      <Space direction="vertical" size="small" style={{ width: '100%' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Space>
            <Badge count={index + 1} style={{ backgroundColor: '#42A5F5' }} />
            {/* 区分网络搜索和本地文档：网络搜索显示URL，本地文档显示filename */}
            {reference.url && reference.url !== '未知来源' && reference.url !== '' ? (
              <Tooltip title={reference.url}>
                <Space>
                  <LinkOutlined style={{ color: '#1976D2' }} />
                  <Text strong style={{ fontSize: '14px', color: '#172B4D' }}>
                    {reference.url.length > 40 ? reference.url.substring(0, 40) + '...' : reference.url}
                  </Text>
                </Space>
              </Tooltip>
            ) : (
              <Text strong style={{ fontSize: '14px', color: '#172B4D' }}>
                {reference.filename || '未知文件'}
              </Text>
            )}
          </Space>
          <Button
            type="text"
            size="small"
            icon={expanded ? <UpOutlined /> : <DownOutlined />}
            onClick={(e) => {
              e.stopPropagation();
              setExpanded(!expanded);
            }}
          />
        </div>

        {expanded && (
          <div>
            <Divider style={{ margin: '8px 0' }} />

            {/* 如果是网络搜索，显示可点击的URL链接 */}
            {reference.url && reference.url !== '未知来源' && reference.url !== '' && (
              <div style={{ marginBottom: '8px' }}>
                <a
                  href={reference.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  style={{
                    fontSize: '12px',
                    color: '#1976D2',
                    textDecoration: 'none',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px'
                  }}
                  onClick={(e) => e.stopPropagation()}
                >
                  <LinkOutlined />
                  <span style={{
                    overflow: 'hidden',
                    textOverflow: 'ellipsis',
                    whiteSpace: 'nowrap'
                  }}>
                    {reference.url}
                  </span>
                </a>
              </div>
            )}

            <Paragraph
              style={{
                fontSize: '13px',
                lineHeight: '1.6',
                margin: 0,
                color: '#595959',
                maxHeight: '200px',
                overflow: 'auto',
                background: '#fafafa',
                padding: '12px',
                borderRadius: '6px',
                border: '1px solid #e8e8e8'
              }}
            >
              {reference.content || '无内容'}
            </Paragraph>

            {reference.chunk_id && (
              <div style={{ marginTop: '8px' }}>
                <Tag color="#42A5F5" size="small">
                  ID: {reference.chunk_id}
                </Tag>
              </div>
            )}
          </div>
        )}
      </Space>
    </Card>
  );
}

function ReferencesSidebar({ references, isOpen, onClose, highlightedReference, onHighlightChange }) {
  const { t } = useContext(LanguageContext);

  // 自动滚动到高亮的引用
  React.useEffect(() => {
    if (highlightedReference !== null && isOpen) {
      const element = document.getElementById(`reference-${highlightedReference}`);
      if (element) {
        element.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    }
  }, [highlightedReference, isOpen]);

  return (
    <Drawer
      title={
        <Space>
          <FileTextOutlined style={{ color: '#1976D2' }} />
          <span style={{ fontSize: '16px', fontWeight: 500 }}>{t.referencesTitle}</span>
          <Badge count={references.length} style={{ backgroundColor: '#42A5F5' }} />
        </Space>
      }
      placement="right"
      onClose={onClose}
      open={isOpen}
      width={450}
      extra={
        <Button
          type="text"
          icon={<CloseOutlined />}
          onClick={onClose}
          style={{ color: '#666' }}
        />
      }
    >
      <Space direction="vertical" size="middle" style={{ width: '100%' }}>
        {references.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '60px 20px' }}>
            <FileTextOutlined style={{ fontSize: '56px', color: '#DFE1E6', marginBottom: '16px' }} />
            <Text type="secondary" style={{ fontSize: '15px' }}>{t.noReferences}</Text>
          </div>
        ) : (
          <>
            <div style={{ marginBottom: '16px' }}>
              <Text type="secondary" style={{ fontSize: '14px', color: '#6B778C' }}>
                {t.referencesHint.replace('{count}', references.length)}
              </Text>
            </div>
            
            <div style={{ maxHeight: 'calc(100vh - 200px)', overflowY: 'auto' }}>
              {references.map((reference, index) => (
                <div
                  key={index}
                  id={`reference-${index}`}
                  style={{ marginBottom: '8px' }}
                >
                  <ReferenceCard
                    reference={reference}
                    index={index}
                    isHighlighted={highlightedReference === index}
                    onHighlight={onHighlightChange}
                  />
                </div>
              ))}
            </div>
          </>
        )}
      </Space>
    </Drawer>
  );
}

export default ReferencesSidebar;