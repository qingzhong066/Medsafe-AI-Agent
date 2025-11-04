import zhCN from 'antd/locale/zh_CN';

// Ant Design 简约主题配置
const antdTheme = {
  token: {
    // 主色调 - 简约黑白灰
    colorPrimary: '#1a1a1a',
    colorInfo: '#595959',
    colorSuccess: '#52c41a',
    colorWarning: '#faad14',
    colorError: '#ff4d4f',
    colorLink: '#1a1a1a',

    // 背景色
    colorBgBase: '#FFFFFF',
    colorBgContainer: '#FFFFFF',
    colorBgElevated: '#FFFFFF',
    colorBgLayout: '#fafafa',

    // 文本颜色
    colorText: '#1a1a1a',
    colorTextSecondary: '#595959',
    colorTextTertiary: '#8c8c8c',
    colorTextQuaternary: '#d9d9d9',

    // 边框
    colorBorder: '#e8e8e8',
    colorBorderSecondary: '#f0f0f0',

    // 圆角
    borderRadius: 6,
    borderRadiusLG: 8,
    borderRadiusSM: 4,
    borderRadiusXS: 2,

    // 阴影
    boxShadow: '0 2px 8px rgba(0, 0, 0, 0.06)',
    boxShadowSecondary: '0 1px 4px rgba(0, 0, 0, 0.04)',

    // 字体
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans", sans-serif, "Apple Color Emoji", "Segoe UI Emoji", "Segoe UI Symbol", "Noto Color Emoji", "Microsoft YaHei"',
    fontSize: 14,
    fontSizeHeading1: 38,
    fontSizeHeading2: 30,
    fontSizeHeading3: 24,
    fontSizeHeading4: 20,
    fontSizeHeading5: 16,
    fontSizeLG: 16,
    fontSizeSM: 12,

    // 行高
    lineHeight: 1.5715,
    lineHeightHeading1: 1.2,
    lineHeightHeading2: 1.35,
    lineHeightHeading3: 1.4,

    // 间距
    padding: 16,
    paddingLG: 24,
    paddingMD: 20,
    paddingSM: 12,
    paddingXS: 8,
    paddingXXS: 4,

    margin: 16,
    marginLG: 24,
    marginMD: 20,
    marginSM: 12,
    marginXS: 8,
    marginXXS: 4,

    // 控件高度
    controlHeight: 40,
    controlHeightLG: 48,
    controlHeightSM: 32,

    // 动画
    motionDurationSlow: '0.3s',
    motionDurationMid: '0.2s',
    motionDurationFast: '0.1s',

    // Z-Index
    zIndexPopupBase: 1000,
    zIndexBase: 0,
  },

  components: {
    Button: {
      controlHeight: 36,
      controlHeightLG: 40,
      borderRadius: 6,
      fontWeight: 500,
    },

    Card: {
      borderRadiusLG: 8,
      headerBg: 'transparent',
    },

    Input: {
      controlHeight: 36,
      controlHeightLG: 40,
      borderRadius: 6,
    },

  },
};

export { antdTheme, zhCN };
