export const translations = {
  zh: {
    // App
    appTitle: 'MedSafe',
    menuQuery: '药物查询',
    menuUpload: '数据上传',
    menuExamples: '示例',

    // QueryInterface
    importantNotice: '重要提示',
    disclaimer: '本系统仅供医疗专业人员参考，不能替代医生的专业判断。用药决策请咨询专业医生或药师。',
    queryTitle: '请输入您的药物安全问题',
    queryPlaceholder: '例如：阿司匹林和华法林可以一起服用吗？',
    queryHint: '💡 按 Ctrl+Enter 快速查询',
    showReasoning: '显示推理过程',
    enableReflection: '启用智能反思',
    analyzeButton: '🔍 智能分析',
    analyzing: 'AI正在分析中...',
    analyzingTitle: 'AI正在分析您的问题...',
    analyzingDesc: '这可能需要 10-30 秒，请耐心等待',
    aiResult: '🧠 AI 分析结果',
    reasoningProcess: '🔍 推理过程',
    enterQuery: '请输入查询内容',
    analysisComplete: 'AI分析完成',
    ensureBackend: '请确保后端服务正在运行',
    viewReferences: '查看引用',
    referencesTitle: '引用来源',
    noReferences: '暂无引用来源',
    referencesHint: '💡 点击引用标志查看详细内容，共 {count} 个引用来源',

    // UploadInterface
    uploadTitle: '数据上传',
    uploadDesc: '上传药物相关的文档（支持 PDF、TXT、Word 等格式）',
    selectFile: '选择文件',
    uploadButton: '上传',
    uploading: '上传中...',
    uploadSuccess: '文件上传成功',
    uploadError: '上传失败',
    selectFileFirst: '请先选择文件',
    dragUpload: '点击或拖拽文件到此区域上传',
    uploadLimit: '支持单个或批量上传。严禁上传违规文件。',
    uploadSelectFileFirst: '请选择文件',
    uploadResetConfirm: '⚠️ 警告：重置数据库将删除所有现有数据！\n\n确定要继续吗？',
    uploadSuccessToast: '上传成功！处理了 {files} 个文件，生成了 {chunks} 个文本块',
    uploadFailure: '上传失败',
    uploadGenericError: '请检查文件格式和网络连接',
    uploadSupportedTitle: '支持的文件格式',
    uploadSupportedFormats: '📄 .txt（纯文本）、.md（Markdown）、.pdf（PDF文档）、.docx（Word文档）',
    uploadSupportedLimit: '单个文件最大 10MB，支持批量上传',
    uploadSelectTitle: '选择药物数据文件',
    uploadSelectButton: '点击选择文件',
    uploadDropHint: '点击选择文件或拖拽文件到此处',
    uploadSelectedFilesLabel: '已选择 {count} 个文件',
    uploadResetLabel: '重置数据库（删除所有现有数据）',
    uploadResetDescription: '启用后将清空 Milvus 向量库并重新导入新文件',
    uploadResetWarning: '启用后将删除现有索引，请谨慎操作。',
    uploadButtonUploading: '上传中...',
    uploadButtonReset: '重置并上传',
    uploadButtonDefault: '上传到数据库',
    uploadProgressLabel: '上传进度: {percent}%',
    uploadResultTitle: '上传成功！',
    uploadStatFiles: '处理文件数',
    uploadStatDocs: '添加文档数',
    uploadStatChunks: '总文本块数',
    uploadFileDetails: '文件详情',
    uploadChunkBadge: '{count} 块',
    uploadFormatTitle: '📝 文件内容格式建议',
    uploadExampleContent: `药物名称：阿司匹林

【适应症】
1. 解热、镇痛
2. 预防心脑血管疾病

【用法用量】
口服：成人一次50-100mg，一日3次

【不良反应】
1. 胃肠道反应：恶心、呕吐
2. 过敏反应：皮疹、哮喘

【禁忌】
1. 对本品过敏者
2. 消化道溃疡患者`,
    uploadRemoveFile: '移除',

    // ExamplesPanel
    examplesTitle: '常见问题示例',
    examplesDesc: '点击下方示例快速开始查询',
    clickToUse: '点击使用',
  },

  en: {
    // App
    appTitle: 'MedSafe',
    menuQuery: 'Drug Query',
    menuUpload: 'Data Upload',
    menuExamples: 'Examples',

    // QueryInterface
    importantNotice: 'Important Notice',
    disclaimer: 'This system is for reference by healthcare professionals only and cannot replace professional medical judgment. Please consult a doctor or pharmacist for medication decisions.',
    queryTitle: 'Enter Your Drug Safety Question',
    queryPlaceholder: 'e.g., Can aspirin and warfarin be taken together?',
    queryHint: '💡 Press Ctrl+Enter for quick query',
    showReasoning: 'Show Reasoning',
    enableReflection: 'Enable Reflection',
    analyzeButton: '🔍 Analyze',
    analyzing: 'AI is analyzing...',
    analyzingTitle: 'AI is analyzing your question...',
    analyzingDesc: 'This may take 10-30 seconds, please be patient',
    aiResult: '🧠 AI Analysis Result',
    reasoningProcess: '🔍 Reasoning Process',
    enterQuery: 'Please enter query content',
    analysisComplete: 'AI analysis complete',
    ensureBackend: 'Please ensure the backend service is running',
    viewReferences: 'View References',
    referencesTitle: 'References',
    noReferences: 'No references available',
    referencesHint: '💡 Click on reference markers to view details. Total: {count} reference(s)',

    // UploadInterface
    uploadTitle: 'Data Upload',
    uploadDesc: 'Upload drug-related documents (PDF, TXT, Word, etc.)',
    selectFile: 'Select File',
    uploadButton: 'Upload',
    uploading: 'Uploading...',
    uploadSuccess: 'File uploaded successfully',
    uploadError: 'Upload failed',
    selectFileFirst: 'Please select a file first',
    dragUpload: 'Click or drag file to this area to upload',
    uploadLimit: 'Support single or bulk upload. Uploading illegal files is strictly prohibited.',
    uploadSelectFileFirst: 'Please select file(s)',
    uploadResetConfirm: '⚠️ Warning: Resetting the database will delete all existing data.\n\nContinue?',
    uploadSuccessToast: 'Upload complete! Processed {files} file(s) and generated {chunks} chunks.',
    uploadFailure: 'Upload failed',
    uploadGenericError: 'Check the file format and your network connection',
    uploadSupportedTitle: 'Supported file formats',
    uploadSupportedFormats: '📄 .txt (plain text), .md (Markdown), .pdf (PDF), .docx (Word)',
    uploadSupportedLimit: 'Maximum 10 MB per file, batch upload supported',
    uploadSelectTitle: 'Select drug data files',
    uploadSelectButton: 'Choose files',
    uploadDropHint: 'Click to choose or drag files here',
    uploadSelectedFilesLabel: '{count} file(s) selected',
    uploadResetLabel: 'Reset vector database (delete all existing data)',
    uploadResetDescription: 'Clears the current Milvus index before importing new files.',
    uploadResetWarning: 'This will wipe existing knowledge-base entries—enable with caution.',
    uploadButtonUploading: 'Uploading...',
    uploadButtonReset: 'Reset & Upload',
    uploadButtonDefault: 'Upload',
    uploadProgressLabel: 'Upload progress: {percent}%',
    uploadResultTitle: 'Upload succeeded!',
    uploadStatFiles: 'Files processed',
    uploadStatDocs: 'Documents added',
    uploadStatChunks: 'Total chunks',
    uploadFileDetails: 'File details',
    uploadChunkBadge: '{count} chunks',
    uploadFormatTitle: '📝 Suggested document template',
    uploadExampleContent: `Drug Name: Aspirin

Indications
1. Analgesic and antipyretic
2. Prevention of cardiovascular events

Dosage
Oral: adults 50-100 mg each time, three times daily

Adverse Reactions
1. Gastrointestinal: nausea, vomiting
2. Allergy: rash, asthma

Contraindications
1. Known hypersensitivity
2. Peptic ulcer disease`,
    uploadRemoveFile: 'Remove',

    // ExamplesPanel
    examplesTitle: 'Common Question Examples',
    examplesDesc: 'Click an example below to start querying',
    clickToUse: 'Click to Use',
  }
};

export const getTranslation = (lang) => {
  return translations[lang] || translations.zh;
};
