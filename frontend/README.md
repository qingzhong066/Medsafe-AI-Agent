# MedSafe Frontend - 药物相互作用智能检查器前端

基于 **React 18** 与 **Ant Design 5** 构建的临床辅助界面，为 MedSafe 药物相互作用智能检查器提供医护友好、可快速上手的体验。界面覆盖处方审核、知识库维护、示例演示等核心流程，并与 FastAPI 后端实时交互。

## ✨ 核心特性

- **药物查询工作台**：输入自然语言问题即可触发代理分析，支持显示推理过程、反思模式和 Markdown 富文本输出。
- **知识库上传中心**：批量导入指南或病历，展示校验、上传进度与入库统计，可选重置数据库。
- **示例查询库**：按类别整理常用问题，一键回填至查询面板，便于验证知识库效果。
- **一致的视觉体验**：统一使用 Ant Design 组件体系与主题 Token，兼顾大屏信息密度与触控交互。

## 🚀 快速开始

```bash
cd frontend
npm install
npm start
```

前端默认请求 `http://localhost:8000`，启动后会在浏览器打开 `http://localhost:3000`。

## 📦 主要依赖

- `react`, `react-dom`：前端基础框架
- `antd`, `@ant-design/icons`：组件库与图标体系
- `axios`：HTTP 客户端
- `react-markdown`：Markdown 渲染
- `framer-motion`：补充动画能力

## 📁 目录结构

```
frontend/
├── public/                  # 静态资源与 HTML 模板
├── src/
│   ├── components/          # 页面级组件
│   │   ├── QueryInterface.js
│   │   ├── UploadInterface.js
│   │   ├── ExamplesPanel.js
│   │   ├── ReferencesSidebar.js
│   │   ├── Header.js
│   │   └── Footer.js
│   ├── locales/             # 中英文文案
│   ├── App.js               # 主布局与侧边导航
│   ├── antdTheme.js         # Ant Design 主题定制
│   ├── index.css            # 全局样式
│   └── index.js             # 应用入口
├── package.json
└── README.md
```

## 🧩 设计约定

- 布局采用 `Layout.Sider` + 内容区组合，栅格系统基于 `Row`/`Col`。
- 主题 Token 在 `antdTheme.js` 中集中维护，涵盖主色、文本、圆角等。
- 操作反馈使用 `message`、`Alert`、`Spin`、`Badge` 等组件，保持即时感。
- 表单控件保证 placeholder、title 或辅助文本，便于医护快速理解。

## 🧪 测试与调试

- `npm test` 运行 React Testing Library。
- 查询面板支持 `Ctrl + Enter` 快捷提交，可结合浏览器 Network 面板查看 API 响应与引用数据。
- 若需调整主题或 Token，只需修改 `ConfigProvider` 的 `theme` 对象即可全局生效。

## 🤝 与后端协作

前端依赖的关键接口：

- `POST /api/query`：触发药物分析与引用检索
- `POST /api/upload`：上传文件并控制是否重建索引
- `GET /api/examples`：拉取示例查询列表

若修改后端地址，请同步更新 `src/components/QueryInterface.js` 与 `UploadInterface.js` 中的 `API_BASE_URL`。

---

如需扩展页面功能，推荐在 `antdTheme.js` 先定义所需 Token，再复用现有组件范式，以保持一致的产品体验。
