import React from 'react';
import { Typography, Space, Divider } from 'antd';

const { Text, Link } = Typography;

function Footer() {
  return (
    <footer
      style={{
        background: '#f5f5f5',
        borderTop: '1px solid #e8e8e8',
        padding: '24px 0',
        marginTop: '48px',
      }}
    >
      <div
        style={{
          maxWidth: '1200px',
          margin: '0 auto',
          padding: '0 24px',
          textAlign: 'center',
        }}
      >
        <Space size={16} wrap style={{ justifyContent: 'center', width: '100%' }}>
          <Link href="http://localhost:8000/docs" target="_blank">
            API 文档
          </Link>
          <Divider type="vertical" />
          <Link href="http://localhost:8000/health" target="_blank">
            系统状态
          </Link>
          <Divider type="vertical" />
          <Text type="secondary">v1.0.0</Text>
        </Space>

        <div style={{ marginTop: '12px' }}>
          <Text type="secondary">
            ⚠️ 本系统仅供医疗专业人员参考，不能替代医生的专业判断
          </Text>
        </div>

        <div style={{ marginTop: '12px' }}>
          <Text type="secondary">© 2025 MedSafe - 药物相互作用智能检查器</Text>
        </div>

        <div style={{ marginTop: '4px' }}>
          <Text style={{ fontSize: '12px', color: '#8c8c8c' }}>
            Powered by AI Agent + RAG Technology
          </Text>
        </div>
      </div>
    </footer>
  );
}

export default Footer;
