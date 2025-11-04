import React, { useState, createContext } from 'react';
import {
  Layout,
  Menu,
  Typography,
  Button,
  Space,
} from 'antd';
import {
  MedicineBoxOutlined,
  UploadOutlined,
  BookOutlined,
  GlobalOutlined,
} from '@ant-design/icons';
import QueryInterface from './components/QueryInterface';
import UploadInterface from './components/UploadInterface';
import ExamplesPanel from './components/ExamplesPanel';
import { getTranslation } from './locales';

const { Sider, Content } = Layout;
const { Title } = Typography;

export const LanguageContext = createContext();

function App() {
  const [selectedKey, setSelectedKey] = useState('query');
  const [collapsed, setCollapsed] = useState(false);
  const [language, setLanguage] = useState('zh');

  const t = getTranslation(language);

  const menuItems = [
    {
      key: 'query',
      icon: <MedicineBoxOutlined />,
      label: t.menuQuery,
    },
    {
      key: 'upload',
      icon: <UploadOutlined />,
      label: t.menuUpload,
    },
    {
      key: 'examples',
      icon: <BookOutlined />,
      label: t.menuExamples,
    },
  ];

  const toggleLanguage = () => {
    setLanguage(prev => prev === 'zh' ? 'en' : 'zh');
  };

  const renderContent = () => {
    switch (selectedKey) {
      case 'query':
        return <QueryInterface />;
      case 'upload':
        return <UploadInterface />;
      case 'examples':
        return (
          <ExamplesPanel
            onSelectExample={(query) => {
              setSelectedKey('query');
              setTimeout(() => {
                const event = new CustomEvent('selectExample', { detail: query });
                window.dispatchEvent(event);
              }, 100);
            }}
          />
        );
      default:
        return <QueryInterface />;
    }
  };

  return (
    <LanguageContext.Provider value={{ language, t }}>
      <Layout style={{ minHeight: '100vh', background: '#fafafa' }}>
        {/* 左侧边栏 */}
        <Sider
          collapsible
          collapsed={collapsed}
          onCollapse={setCollapsed}
          width={240}
          style={{
            background: '#fff',
            borderRight: '1px solid #e8e8e8',
          }}
        >
          {/* Logo */}
          <div
            style={{
              height: '64px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: collapsed ? 'center' : 'space-between',
              padding: collapsed ? '0' : '0 16px',
              borderBottom: '1px solid #e8e8e8',
            }}
          >
            {!collapsed && (
              <>
                <Space size={12}>
                  <div
                    style={{
                      background: 'linear-gradient(135deg, #42A5F5 0%, #1976D2 100%)',
                      borderRadius: '8px',
                      padding: '8px',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    <MedicineBoxOutlined style={{ color: '#ffffff', fontSize: 20 }} />
                  </div>
                  <Title
                    level={4}
                    style={{
                      margin: 0,
                      fontSize: '18px',
                      fontWeight: 600,
                      color: '#1a1a1a',
                    }}
                  >
                    {t.appTitle}
                  </Title>
                </Space>
                <Button
                  type="text"
                  icon={<GlobalOutlined />}
                  onClick={toggleLanguage}
                  title={language === 'zh' ? 'Switch to English' : '切换到中文'}
                  style={{ fontSize: '16px' }}
                >
                  {language === 'zh' ? 'EN' : '中'}
                </Button>
              </>
            )}
            {collapsed && (
              <Space direction="vertical" size={8}>
                <div
                  style={{
                    background: 'linear-gradient(135deg, #42A5F5 0%, #1976D2 100%)',
                    borderRadius: '8px',
                    padding: '8px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                  }}
                >
                  <MedicineBoxOutlined style={{ color: '#ffffff', fontSize: 20 }} />
                </div>
                <Button
                  type="text"
                  icon={<GlobalOutlined />}
                  onClick={toggleLanguage}
                  title={language === 'zh' ? 'Switch to English' : '切换到中文'}
                />
              </Space>
            )}
          </div>

          {/* 菜单 */}
          <Menu
            mode="inline"
            selectedKeys={[selectedKey]}
            onClick={({ key }) => setSelectedKey(key)}
            items={menuItems}
            style={{
              background: 'transparent',
              border: 'none',
              marginTop: '8px',
            }}
          />
        </Sider>

        {/* 主内容 */}
        <Layout style={{ background: '#fafafa' }}>
          <Content style={{ padding: '24px', minHeight: '100vh' }}>
            <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
              {renderContent()}
            </div>
          </Content>
        </Layout>
      </Layout>
    </LanguageContext.Provider>
  );
}

export default App;
