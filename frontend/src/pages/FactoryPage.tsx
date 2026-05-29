import React from 'react';
import { Table, Button, Space, Card } from 'antd';
import { PlusOutlined } from '@ant-design/icons';

const columns = [
  { title: '工厂名称', dataIndex: 'name', key: 'name' },
  { title: '位置', dataIndex: 'location', key: 'location' },
  { title: '车间数量', dataIndex: 'workshopCount', key: 'workshopCount' },
  { title: '工序数量', dataIndex: 'processCount', key: 'processCount' },
  { title: '产品类别', dataIndex: 'productCategory', key: 'productCategory' },
  {
    title: '操作',
    key: 'action',
    render: () => (
      <Space>
        <Button type="link">编辑</Button>
        <Button type="link">查看</Button>
      </Space>
    ),
  },
];

const FactoryPage: React.FC = () => {
  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <h3>工厂管理</h3>
        <Button type="primary" icon={<PlusOutlined />}>
          新建工厂
        </Button>
      </div>
      <Card>
        <Table
          columns={columns}
          dataSource={[]}
          rowKey="factory_id"
          pagination={{ pageSize: 10 }}
        />
      </Card>
    </div>
  );
};

export default FactoryPage;
