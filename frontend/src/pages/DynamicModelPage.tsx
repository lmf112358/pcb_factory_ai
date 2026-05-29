import React, { useState } from 'react';
import { Card, Form, InputNumber, Button, Descriptions, message, Space, Slider } from 'antd';

interface DynamicResult {
  k_factor: number;
  hourly_cooling_demand: number;
  dynamic_cooling_lower_bound: number | null;
  dynamic_cooling_upper_bound: number | null;
  is_clamped: boolean;
}

const factorLabels: Record<string, string> = {
  G: '地理位置 G',
  C: '气候季节 C',
  S: '日照辐射 S',
  W: '天气状况 W',
  O: '外墙朝向 O',
  L: '负荷率 L',
  A: '换气次数 A',
  E: '设备状态 E',
  COP: '能效系数 COP',
};

const factorRanges: Record<string, [number, number]> = {
  G: [1.0, 1.3],
  C: [1.05, 1.25],
  S: [1.0, 1.35],
  W: [0.85, 1.0],
  O: [1.0, 1.25],
  L: [1.05, 1.12],
  A: [1.0, 1.12],
  E: [1.2, 1.5],
  COP: [0.85, 0.95],
};

const DynamicModelPage: React.FC = () => {
  const [form] = Form.useForm();
  const [result, setResult] = useState<DynamicResult | null>(null);
  const [loading, setLoading] = useState(false);

  const handleCalculate = async (values: any) => {
    setLoading(true);
    try {
      const payload = {
        process_id: 'dynamic_calc',
        static_cooling_load_normal: values.static_cooling_load_normal,
        qmin_static: values.qmin_static || null,
        qmax_static: values.qmax_static || null,
        factors: {
          G: values.G,
          C: values.C,
          S: values.S,
          W: values.W,
          O: values.O,
          L: values.L,
          A: values.A,
          E: values.E,
          COP: values.COP,
        },
      };

      const response = await fetch('http://localhost:8001/api/v1/calculations/dynamic', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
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
      <h3 style={{ marginBottom: 24 }}>动态K因子耗冷量计算</h3>
      <Space direction="vertical" style={{ width: '100%' }} size="large">
        <Card title="输入参数">
          <Form
            form={form}
            layout="vertical"
            onFinish={handleCalculate}
            initialValues={{
              static_cooling_load_normal: 96.0,
              G: 1.1, C: 1.2, S: 1.3, W: 0.95,
              O: 1.15, L: 1.1, A: 1.08, E: 1.4, COP: 0.88,
            }}
            style={{ maxWidth: 800 }}
          >
            <Form.Item label="静态耗冷量 (kW)" name="static_cooling_load_normal" rules={[{ required: true }]}>
              <InputNumber min={0} step={0.1} style={{ width: 200 }} />
            </Form.Item>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 16 }}>
              {Object.keys(factorLabels).map((factor) => {
                const [min, max] = factorRanges[factor];
                const note = factor === 'COP' ? '（反向：高能效=低系数）' : '';
                return (
                  <Form.Item
                    key={factor}
                    label={`${factorLabels[factor]}${note}`}
                    name={factor}
                    rules={[{ required: true }]}
                  >
                    <InputNumber
                      min={min}
                      max={max}
                      step={0.01}
                      style={{ width: '100%' }}
                    />
                  </Form.Item>
                );
              })}
            </div>

            <Space>
              <Form.Item label="静态下限 Qmin" name="qmin_static" style={{ display: 'inline-block' }}>
                <InputNumber min={0} step={1} />
              </Form.Item>
              <Form.Item label="静态上限 Qmax" name="qmax_static" style={{ display: 'inline-block' }}>
                <InputNumber min={0} step={1} />
              </Form.Item>
            </Space>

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
              <Descriptions.Item label="K因子值">
                <strong style={{ color: '#1677ff', fontSize: 16 }}>{result.k_factor}</strong>
              </Descriptions.Item>
              <Descriptions.Item label="是否被截断">
                {result.is_clamped ? '是' : '否'}
              </Descriptions.Item>
              <Descriptions.Item label="动态耗冷下限" span={1}>
                {result.dynamic_cooling_lower_bound ?? 'N/A'} kW
              </Descriptions.Item>
              <Descriptions.Item label="动态耗冷上限" span={1}>
                {result.dynamic_cooling_upper_bound ?? 'N/A'} kW
              </Descriptions.Item>
              <Descriptions.Item label="小时级冷量需求" span={2}>
                <strong style={{ color: result.is_clamped ? '#ff4d4f' : '#52c41a', fontSize: 18 }}>
                  {result.hourly_cooling_demand} kW
                </strong>
              </Descriptions.Item>
            </Descriptions>
          </Card>
        )}
      </Space>
    </div>
  );
};

export default DynamicModelPage;
