import React from 'react';
import { Card, Row, Col, Statistic } from 'antd';
import { ThunderboltOutlined, ExperimentOutlined, CheckCircleOutlined, FactoryOutlined } from '@ant-design/icons';

const DashboardPage: React.FC = () => {
  return (
    <div>
      <h3 style={{ marginBottom: 24 }}>系统概览</h3>
      <Row gutter={[16, 16]}>
        <Col span={8}>
          <Card>
            <Statistic
              title="工厂数量"
              value={0}
              prefix={<FactoryOutlined />}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="工序数量"
              value={0}
              prefix={<ExperimentOutlined />}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="预计节能率"
              value={15}
              suffix="%"
              prefix={<ThunderboltOutlined />}
            />
          </Card>
        </Col>
      </Row>
      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col span={12}>
          <Card title="实施进度">
            <div style={{ marginBottom: 12 }}>
              <CheckCircleOutlined style={{ color: '#52c41a', marginRight: 8 }} />
              第一阶段：静态模型与对象群构建
            </div>
            <div style={{ marginBottom: 12, color: '#999' }}>
              <CheckCircleOutlined style={{ marginRight: 8 }} />
              第二阶段：动态影响模型与K因子
            </div>
            <div style={{ marginBottom: 12, color: '#999' }}>
              <CheckCircleOutlined style={{ marginRight: 8 }} />
              第三阶段：全厂冷量需求汇总
            </div>
            <div style={{ marginBottom: 12, color: '#999' }}>
              <CheckCircleOutlined style={{ marginRight: 8 }} />
              第四阶段：仿真平台与8760h需求表
            </div>
            <div style={{ marginBottom: 12, color: '#999' }}>
              <CheckCircleOutlined style={{ marginRight: 8 }} />
              第五阶段：数据接口与控制闭环
            </div>
          </Card>
        </Col>
        <Col span={12}>
          <Card title="快速操作">
            <p>• 进入 <a href="/chat">NL对话</a> 通过自然语言录入工序信息</p>
            <p>• 进入 <a href="/static-model">静态模型</a> 计算工序耗冷量</p>
            <p>• 进入 <a href="/dynamic-model">动态模型</a> 模拟动态冷量需求</p>
            <p>• 进入 <a href="/factories">工厂管理</a> 管理工厂拓扑结构</p>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default DashboardPage;
