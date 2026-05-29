import React, { useState } from 'react';
import { Card, Form, InputNumber, Button, Descriptions, message, Space, Divider } from 'antd';

interface StaticResult {
  base_load: number;
  personnel_load: number;
  equipment_load: number;
  lighting_load: number;
  static_cooling_load_normal: number;
}

const StaticModelPage: React.FC = () => {
  const [form] = Form.useForm();
  const [result, setResult] = useState<StaticResult | null>(null);
  const [loading, setLoading] = useState(false);

  const handleCalculate = async (values: any) => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8001/api/v1/calculations/static', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(values),
      });
      const data = await response.json();
      setResult(data);
    } catch (err) {
      message.error('计算失败，请确保服务已启动');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h3 style={{ marginBottom: 24 }}>静态耗冷量计算</h3>
      <Space direction="vertical" style={{ width: '100%' }} size="large">
        <Card title="输入参数">
          <Form
            form={form}
            layout="vertical"
            onFinish={handleCalculate}
            initialValues={{
              area: 80,
              base_cooling_load_per_sqm: 1.2,
              num_personnel: 5,
              total_lighting_power: 10,
              total_equipment_heat_power: 20,
            }}
            style={{ maxWidth: 600 }}
          >
            <Form.Item label="空间面积 (㎡)" name="area" rules={[{ required: true }]}>
              <InputNumber min={0} style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item label="单位面积基准冷量 (kW/㎡)" name="base_cooling_load_per_sqm" rules={[{ required: true }]}>
              <InputNumber min={0} step={0.1} style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item label="人员数量" name="num_personnel">
              <InputNumber min={0} style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item label="照明总功率 (kW)" name="total_lighting_power">
              <InputNumber min={0} step={0.1} style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item label="设备散热功率 (kW)" name="total_equipment_heat_power">
              <InputNumber min={0} step={0.1} style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item>
              <Button type="primary" htmlType="submit" loading={loading}>
                计算
              </Button>
            </Form.Item>
          </Form>
        </Card>

        {result && (
          <Card title="计算结果">
            <Descriptions column={2} bordered>
              <Descriptions.Item label="基础冷负荷">{result.base_load} kW</Descriptions.Item>
              <Descriptions.Item label="人员散热冷负荷">{result.personnel_load} kW</Descriptions.Item>
              <Descriptions.Item label="设备散热冷负荷">{result.equipment_load} kW</Descriptions.Item>
              <Descriptions.Item label="照明散热冷负荷">{result.lighting_load} kW</Descriptions.Item>
              <Descriptions.Item label="正常工况静态耗冷量" span={2}>
                <strong style={{ color: '#1677ff', fontSize: 18 }}>
                  {result.static_cooling_load_normal} kW
                </strong>
              </Descriptions.Item>
            </Descriptions>
          </Card>
        )}
      </Space>
    </div>
  );
};

export default StaticModelPage;
