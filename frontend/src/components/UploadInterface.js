import React, { useState, useRef, useContext } from 'react';
import {
  Card,
  Space,
  Button,
  Alert,
  Typography,
  Switch,
  Progress,
  Badge,
  Divider,
  List,
  message,
  Row,
  Col,
  Statistic,
} from 'antd';
import {
  InboxOutlined,
  CheckCircleOutlined,
  WarningOutlined,
  UploadOutlined,
  FileTextOutlined,
} from '@ant-design/icons';
import axios from 'axios';
import { LanguageContext } from '../App';

const { Title, Text, Paragraph } = Typography;
const API_BASE_URL = 'http://localhost:8000';

function UploadInterface() {
  const { t } = useContext(LanguageContext);
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [resetDatabase, setResetDatabase] = useState(false);
  const [uploadResult, setUploadResult] = useState(null);
  const fileInputRef = useRef(null);

  const formatTemplate = (template, replacements = {}) => {
    const base = template || '';
    return Object.entries(replacements).reduce((acc, [key, value]) => {
      return acc.replace(`{${key}}`, value);
    }, base);
  };

  const handleFileSelect = (e) => {
    const files = Array.from(e.target.files);
    setSelectedFiles(files);
    setUploadResult(null);
  };

  const handleUpload = async () => {
    if (selectedFiles.length === 0) {
      message.warning(t.uploadSelectFileFirst);
      return;
    }

    if (resetDatabase) {
      const confirmed = window.confirm(t.uploadResetConfirm);
      if (!confirmed) return;
    }

    setUploading(true);
    setUploadProgress(0);
    setUploadResult(null);

    try {
      const formData = new FormData();
      selectedFiles.forEach((file) => {
        formData.append('files', file);
      });

      const response = await axios.post(
        `${API_BASE_URL}/api/upload?reset=${resetDatabase}`,
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
          onUploadProgress: (progressEvent) => {
            const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total);
            setUploadProgress(progress);
          },
        }
      );

      if (response.data.success) {
        setUploadResult(response.data);
        setSelectedFiles([]);
        if (fileInputRef.current) {
          fileInputRef.current.value = '';
        }

        message.success(
          formatTemplate(t.uploadSuccessToast, {
            files: response.data.files_processed,
            chunks: response.data.total_chunks,
          })
        );
      } else {
        throw new Error(response.data.error || t.uploadFailure);
      }
    } catch (error) {
      console.error('Upload error:', error);
      message.error(error.response?.data?.error || error.message || t.uploadGenericError);
    } finally {
      setUploading(false);
      setUploadProgress(0);
    }
  };

  const formatFileSize = (bytes) => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
  };

  return (
    <Space direction="vertical" size="large" style={{ width: '100%' }}>
      {/* 说明 */}
      <Card style={{ borderRadius: '8px' }}>
        <Space direction="vertical" size={8}>
          <Text strong style={{ fontSize: '14px' }}>{t.uploadSupportedTitle}</Text>
          <Text>{t.uploadSupportedFormats}</Text>
          <Text type="secondary" style={{ fontSize: '13px' }}>{t.uploadSupportedLimit}</Text>
        </Space>
      </Card>

      {/* 上传区域 */}
      <Card style={{ borderRadius: '16px' }}>
        <Space direction="vertical" size="large" style={{ width: '100%' }}>
          {/* 文件选择 */}
          <div>
            <Title level={4} style={{ marginBottom: '16px' }}>
              <FileTextOutlined style={{ marginRight: '8px' }} />
              {t.uploadSelectTitle}
            </Title>
            <input
              ref={fileInputRef}
              type="file"
              multiple
              accept=".txt,.md,.pdf,.docx,.doc"
              onChange={handleFileSelect}
              aria-label={t.uploadSelectButton}
              style={{ display: 'none' }}
            />
            <Button
              icon={<InboxOutlined />}
              onClick={() => fileInputRef.current?.click()}
              size="large"
              block
              style={{
                height: '80px',
                fontSize: '16px',
                borderStyle: 'dashed',
                borderWidth: '2px'
              }}
            >
              {t.uploadDropHint}
            </Button>
          </div>

          {/* 已选文件列表 */}
          {selectedFiles.length > 0 && (
            <div>
              <Text strong style={{ fontSize: '16px', marginBottom: '12px', display: 'block' }}>
                {formatTemplate(t.uploadSelectedFilesLabel, { count: selectedFiles.length })}
              </Text>
              <Card
                size="small"
                style={{
                  background: '#fafafa',
                  maxHeight: '200px',
                  overflowY: 'auto',
                  border: '1px solid #e8e8e8'
                }}
              >
                <List
                  size="small"
                  dataSource={selectedFiles}
                  renderItem={(file, index) => (
                    <List.Item key={index}>
                      <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                        <Space>
                          <FileTextOutlined style={{ color: '#42A5F5' }} />
                          <Text>{file.name}</Text>
                        </Space>
                        <Badge
                          count={formatFileSize(file.size)}
                          style={{ backgroundColor: '#42A5F5' }}
                        />
                      </Space>
                    </List.Item>
                  )}
                />
              </Card>
            </div>
          )}

          <Divider />

          {/* 选项 */}
          <Alert
            message={
              <Row align="middle" justify="space-between">
                <Col>
                  <Space direction="vertical" size={0}>
                    <WarningOutlined style={{ color: '#FFA235', fontSize: '20px' }} />
                    <Text strong>{t.uploadResetLabel}</Text>
                    <Text type="secondary" style={{ fontSize: '12px' }}>
                      {t.uploadResetWarning}
                    </Text>
                  </Space>
                </Col>
                <Col>
                  <Switch
                    checked={resetDatabase}
                    onChange={(checked) => setResetDatabase(checked)}
                    aria-label={t.uploadResetLabel}
                  />
                </Col>
              </Row>
            }
            type="warning"
            style={{ borderRadius: '12px' }}
            description={t.uploadResetDescription}
          />

          {/* 上传按钮 */}
          <Button
            type="primary"
            icon={<UploadOutlined />}
            size="large"
            onClick={handleUpload}
            loading={uploading}
            disabled={selectedFiles.length === 0}
            danger={resetDatabase}
            block
            style={{
              height: '48px',
              fontSize: '16px',
              fontWeight: 500
            }}
          >
            {uploading
              ? t.uploadButtonUploading
              : resetDatabase
                ? t.uploadButtonReset
                : t.uploadButtonDefault}
          </Button>

          {/* 上传进度 */}
          {uploading && (
            <div>
              <Text type="secondary" style={{ marginBottom: '8px', display: 'block' }}>
                {formatTemplate(t.uploadProgressLabel, { percent: uploadProgress })}
              </Text>
              <Progress
                percent={uploadProgress}
                strokeColor={{
                  '0%': '#42A5F5',
                  '100%': '#64B5F6',
                }}
                size="default"
              />
            </div>
          )}
        </Space>
      </Card>

      {/* 上传结果 */}
      {uploadResult && (
        <Card
          style={{
            borderRadius: '16px',
            borderColor: '#00C875',
            borderWidth: '2px'
          }}
        >
          <Space direction="vertical" size="large" style={{ width: '100%' }}>
            <Row align="middle">
              <CheckCircleOutlined
                style={{
                  fontSize: '32px',
                  color: '#00C875',
                  marginRight: '12px'
                }}
              />
              <Title level={3} style={{ margin: 0, color: '#00C875' }}>
                {t.uploadResultTitle}
              </Title>
            </Row>

            <Divider />

            <Row gutter={[16, 16]}>
              <Col xs={24} sm={8}>
                <Statistic
                  title={t.uploadStatFiles}
                  value={uploadResult.files_processed}
                  valueStyle={{ color: '#1976D2' }}
                  prefix={<FileTextOutlined />}
                />
              </Col>
              <Col xs={24} sm={8}>
                <Statistic
                  title={t.uploadStatDocs}
                  value={uploadResult.documents_added}
                  valueStyle={{ color: '#66BB6A' }}
                  prefix={<CheckCircleOutlined />}
                />
              </Col>
              <Col xs={24} sm={8}>
                <Statistic
                  title={t.uploadStatChunks}
                  value={uploadResult.total_chunks}
                  valueStyle={{ color: '#42A5F5' }}
                  prefix={<InboxOutlined />}
                />
              </Col>
            </Row>

            {uploadResult.details && uploadResult.details.length > 0 && (
              <>
                <Divider />
                <div>
                  <Text strong style={{ fontSize: '16px', marginBottom: '12px', display: 'block' }}>
                    {t.uploadFileDetails}
                  </Text>
                  <List
                    size="small"
                    dataSource={uploadResult.details}
                    renderItem={(detail, index) => (
                      <List.Item key={index}>
                        <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                          <Text>{detail.filename}</Text>
                          <Space>
                            <Badge count={formatFileSize(detail.size)} style={{ backgroundColor: '#6B778C' }} />
                            <Badge
                              count={formatTemplate(t.uploadChunkBadge, { count: detail.chunks })}
                              style={{ backgroundColor: '#42A5F5' }}
                            />
                          </Space>
                        </Space>
                      </List.Item>
                    )}
                  />
                </div>
              </>
            )}
          </Space>
        </Card>
      )}

      {/* 文件格式说明 */}
      <Card
        title={t.uploadFormatTitle}
        style={{ borderRadius: '16px' }}
        styles={{ header: { borderBottom: '1px solid #DFE1E6' } }}
      >
        <Paragraph>
          <pre
            style={{
              background: '#F5F7FA',
              padding: '16px',
              borderRadius: '8px',
              fontSize: '13px',
              lineHeight: '1.6',
              overflow: 'auto',
              margin: 0,
              color: '#172B4D'
            }}
          >
              {t.uploadExampleContent}
          </pre>
        </Paragraph>
      </Card>
    </Space>
  );
}

export default UploadInterface;
