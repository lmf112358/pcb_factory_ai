import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { ConfigProvider, theme } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import MainLayout from './components/MainLayout';
import FactoryPage from './pages/FactoryPage';
import StaticModelPage from './pages/StaticModelPage';
import DynamicModelPage from './pages/DynamicModelPage';
import ChatPage from './pages/ChatPage';
import DashboardPage from './pages/DashboardPage';

const App: React.FC = () => {
  return (
    <ConfigProvider
      locale={zhCN}
      theme={{
        algorithm: theme.defaultAlgorithm,
        token: {
          colorPrimary: '#1677ff',
          borderRadius: 6,
        },
      }}
    >
      <Routes>
        <Route path="/" element={<MainLayout />}>
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard" element={<DashboardPage />} />
          <Route path="factories" element={<FactoryPage />} />
          <Route path="static-model" element={<StaticModelPage />} />
          <Route path="dynamic-model" element={<DynamicModelPage />} />
          <Route path="chat" element={<ChatPage />} />
        </Route>
      </Routes>
    </ConfigProvider>
  );
};

export default App;
