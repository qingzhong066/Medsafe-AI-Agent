import React, { useState, useEffect, useCallback, useContext } from 'react';
import {
  Card,
  Typography,
  Button,
  Spin,
  Badge,
  Space,
  Row,
  Col,
  message,
} from 'antd';
import { SearchOutlined, BookOutlined, LoadingOutlined } from '@ant-design/icons';
import axios from 'axios';
import { LanguageContext } from '../App';

const { Title, Text } = Typography;
const API_BASE_URL = 'http://localhost:8000';

function ExamplesPanel({ onSelectExample }) {
  const { t } = useContext(LanguageContext);
  const [examples, setExamples] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchExamples = useCallback(async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/examples`);
      setExamples(response.data.examples || []);
    } catch (error) {
      console.error('获取示例失败:', error);
      message.error('获取示例失败，请确保后端服务正在运行');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchExamples();
  }, [fetchExamples]);

  const getCategoryColor = (category) => {
    const colorMap = {
      '单药查询': '#42A5F5',
      '药物相互作用': '#EF5350',
      '用药建议': '#66BB6A',
    };
    return colorMap[category] || '#6B778C';
  };

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '80px 20px' }}>
        <Spin
          indicator={<LoadingOutlined style={{ fontSize: 48, color: '#42A5F5' }} spin />}
          size="large"
        />
        <div style={{ marginTop: '24px' }}>
          <Text type="secondary" style={{ fontSize: '16px' }}>
            加载示例中...
          </Text>
        </div>
      </div>
    );
  }

  return (
    <Space direction="vertical" size="large" style={{ width: '100%' }}>
      <div>
        <Title level={3} style={{ marginBottom: '8px' }}>
          <BookOutlined style={{ marginRight: '8px', color: '#1976D2' }} />
          示例查询
        </Title>
        <Text type="secondary" style={{ fontSize: '15px' }}>
          点击下方示例快速开始查询
        </Text>
      </div>

      {examples.map((category, categoryIndex) => (
        <div key={categoryIndex}>
          <div style={{ marginBottom: '16px' }}>
            <Badge
              color={getCategoryColor(category.category)}
              text={
                <Text strong style={{ fontSize: '16px', color: '#172B4D' }}>
                  {category.category}
                </Text>
              }
            />
          </div>

          <Row gutter={[16, 16]}>
            {category.examples.map((example, exampleIndex) => (
              <Col xs={24} md={12} key={exampleIndex}>
                <Card
                  hoverable
                  style={{
                    borderRadius: '12px',
                    height: '100%',
                    transition: 'all 0.3s ease',
                    cursor: 'pointer',
                  }}
                  styles={{
                    body: {
                      display: 'flex',
                      flexDirection: 'column',
                      height: '100%',
                    }
                  }}
                  onClick={() => onSelectExample(example)}
                  onMouseEnter={(e) => {
                    e.currentTarget.style.transform = 'translateY(-4px)';
                    e.currentTarget.style.boxShadow = '0 8px 24px rgba(66, 165, 245, 0.2)';
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.transform = 'translateY(0)';
                    e.currentTarget.style.boxShadow = '';
                  }}
                >
                  <Space direction="vertical" size="middle" style={{ width: '100%' }}>
                    <Text
                      style={{
                        fontSize: '15px',
                        lineHeight: '1.6',
                        color: '#172B4D',
                        display: 'block',
                      }}
                    >
                      {example}
                    </Text>
                    <Button
                      type="primary"
                      icon={<SearchOutlined />}
                      size="small"
                      ghost
                      onClick={(e) => {
                        e.stopPropagation();
                        onSelectExample(example);
                      }}
                      style={{ alignSelf: 'flex-start' }}
                    >
                      {t.clickToUse}
                    </Button>
                  </Space>
                </Card>
              </Col>
            ))}
          </Row>
        </div>
      ))}
    </Space>
  );
}

export default ExamplesPanel;
