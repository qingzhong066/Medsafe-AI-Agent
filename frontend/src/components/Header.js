import React from 'react';
import { Typography, Space, Tag } from 'antd';
import { MedicineBoxFilled } from '@ant-design/icons';

const { Title, Text } = Typography;

function Header() {
  return (
    <div
      style={{
        background: '#ffffff',
        borderBottom: '1px solid #e8e8e8',
        padding: '16px 0',
        position: 'sticky',
        top: 0,
        zIndex: 10,
        boxShadow: '0 2px 8px rgba(0, 0, 0, 0.06)',
      }}
    >
      <div
        style={{
          maxWidth: '1200px',
          margin: '0 auto',
          padding: '0 24px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          flexWrap: 'wrap',
          gap: '16px',
        }}
      >
        <Space size={16}>
          <div
            style={{
              background: 'linear-gradient(135deg, #42A5F5 0%, #1976D2 100%)',
              borderRadius: '12px',
              padding: '12px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <MedicineBoxFilled style={{ color: '#ffffff', fontSize: 24 }} />
          </div>
          <div>
            <Title level={3} style={{ margin: 0, color: '#15803d' }}>
              MedSafe
            </Title>
            <Text type="secondary" style={{ fontSize: '13px' }}>
              药物相互作用智能检查器
            </Text>
          </div>
        </Space>

        <Space size={8}>
          <Tag color="success" style={{ borderRadius: '999px', padding: '4px 12px' }}>
            AI驱动
          </Tag>
          <Tag color="geekblue" style={{ borderRadius: '999px', padding: '4px 12px' }}>
            v1.0.0
          </Tag>
        </Space>
      </div>
    </div>
  );
}

export default Header;
