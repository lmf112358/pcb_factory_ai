import React, { useState } from 'react';
import { Card, Input, Button, Typography, Space, Tag, Spin } from 'antd';
import { SendOutlined, RobotOutlined, UserOutlined } from '@ant-design/icons';

const { TextArea } = Input;
const { Text } = Typography;

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

const ChatPage: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', content: '您好！我是PCB冷量仿真助手。请告诉我您的工房信息，例如：\n\n"IC封装基板曝光工序，面积80㎡，高度4m，温度要求22±0.5℃，湿度50±5%RH，洁净度Class 10000，5名操作人员。"' },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage: Message = { role: 'user', content: input };
    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8002/api/v1/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ messages: [...messages, userMessage] }),
      });
      const data = await response.json();
      setMessages((prev) => [...prev, { role: 'assistant', content: data.reply }]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: '（服务暂未启动，请启动NL服务后重试）' },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h3 style={{ marginBottom: 24 }}>NL对话信息录入</h3>
      <Card style={{ height: 500, overflowY: 'auto', marginBottom: 16 }}>
        <Space direction="vertical" style={{ width: '100%' }}>
          {messages.map((msg, i) => (
            <div
              key={i}
              style={{
                display: 'flex',
                justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
                marginBottom: 12,
              }}
            >
              <div
                style={{
                  maxWidth: '80%',
                  padding: '12px 16px',
                  borderRadius: 8,
                  background: msg.role === 'user' ? '#1677ff' : '#f5f5f5',
                  color: msg.role === 'user' ? '#fff' : '#333',
                  whiteSpace: 'pre-wrap',
                }}
              >
                <div style={{ marginBottom: 4 }}>
                  <Tag icon={msg.role === 'user' ? <UserOutlined /> : <RobotOutlined />} color={msg.role === 'user' ? 'blue' : 'default'}>
                    {msg.role === 'user' ? '用户' : '助手'}
                  </Tag>
                </div>
                {msg.content}
              </div>
            </div>
          ))}
          {loading && (
            <div style={{ textAlign: 'center' }}>
              <Spin tip="思考中..." />
            </div>
          )}
        </Space>
      </Card>
      <Space style={{ width: '100%' }}>
        <TextArea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="输入工序信息..."
          rows={3}
          onPressEnter={(e) => {
            if (!e.shiftKey) handleSend();
          }}
        />
        <Button
          type="primary"
          icon={<SendOutlined />}
          onClick={handleSend}
          loading={loading}
          style={{ height: 74 }}
        >
          发送
        </Button>
      </Space>
    </div>
  );
};

export default ChatPage;
