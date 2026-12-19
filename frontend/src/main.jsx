import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import { App as AntdApp, ConfigProvider } from 'antd'
import App from './App'
import { AuthProvider } from './context/AuthContext'
import './styles/global.css'

const theme = {
  token: {
    colorPrimary: '#5B4BFF',
    colorInfo: '#5B4BFF',
    colorSuccess: '#16A34A',
    colorWarning: '#F59E0B',
    colorError: '#EF4444',
    colorText: '#171B36',
    colorTextSecondary: '#667085',
    colorTextTertiary: '#98A2B3',
    colorBorder: '#DDE1EC',
    colorBorderSecondary: '#EEF0F6',
    colorBgLayout: '#F5F6FB',
    colorBgContainer: '#FFFFFF',
    borderRadius: 10,
    borderRadiusLG: 16,
    controlHeight: 40,
    fontFamily: "'Inter', 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', system-ui, -apple-system, sans-serif",
    fontSize: 14,
    wireframe: false,
  },
  components: {
    Button: {
      borderRadius: 10,
      borderRadiusLG: 12,
      fontWeight: 600,
      primaryShadow: '0 8px 18px rgba(91, 75, 255, 0.24)',
      defaultShadow: 'none',
    },
    Input: { borderRadius: 10, activeShadow: '0 0 0 3px rgba(91, 75, 255, 0.12)' },
    InputNumber: { borderRadius: 10 },
    Select: { borderRadius: 10, optionSelectedBg: '#F1EFFF' },
    DatePicker: { borderRadius: 10 },
    Card: { borderRadiusLG: 16 },
    Modal: { borderRadiusLG: 18, titleFontSize: 18 },
    Drawer: { borderRadiusLG: 18 },
    Table: {
      headerBg: '#F8F9FD',
      headerColor: '#475467',
      headerSplitColor: 'transparent',
      borderColor: '#EEF0F6',
      rowHoverBg: '#FAFAFF',
      cellPaddingBlock: 14,
    },
    Tabs: { titleFontSize: 15, itemSelectedColor: '#5B4BFF', inkBarColor: '#5B4BFF' },
    Pagination: { itemActiveBg: '#5B4BFF', itemBg: '#FFFFFF' },
    Progress: { defaultColor: '#5B4BFF' },
    Message: { contentBg: '#171B36', colorText: '#FFFFFF' },
    Tooltip: { colorBgSpotlight: '#171B36', borderRadius: 8 },
    Alert: { borderRadiusLG: 12 },
    Segmented: { itemSelectedBg: '#5B4BFF', itemSelectedColor: '#FFFFFF' },
  },
}

ReactDOM.createRoot(document.getElementById('root')).render(
  <ConfigProvider theme={theme}>
    <AntdApp component={false}>
      <BrowserRouter>
        <AuthProvider>
          <App />
        </AuthProvider>
      </BrowserRouter>
    </AntdApp>
  </ConfigProvider>,
)
