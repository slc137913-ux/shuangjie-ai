import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Descriptions, Table, Tag, Button, Spin, Tabs, Space, Modal, Form, Input, message } from 'antd';
import { ArrowLeftOutlined, PlusOutlined } from '@ant-design/icons';
import { fetchCompany, fetchProducts, createProduct, deleteProduct } from '../api/companies';
import type { Company, Product } from '../models/types';

export default function CompanyDetail() {
  const { id } = useParams<{ id: string }>();
  const [company, setCompany] = useState<Company | null>(null);
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [form] = Form.useForm();
  const navigate = useNavigate();

  const load = async () => {
    if (!id) return;
    setLoading(true);
    try {
      const [c, p] = await Promise.all([
        fetchCompany(Number(id)),
        fetchProducts(Number(id)),
      ]);
      setCompany(c);
      setProducts(p.items);
    } catch { message.error('加载失败'); }
    setLoading(false);
  };
  useEffect(() => { load(); }, [id]);

  const handleAddProduct = async () => {
    const vals = await form.validateFields();
    await createProduct(Number(id), vals);
    message.success('产品添加成功');
    setModalOpen(false);
    form.resetFields();
    load();
  };

  const handleDeleteProduct = async (productId: number) => {
    await deleteProduct(productId);
    message.success('产品已删除');
    load();
  };

  if (loading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  if (!company) return <div>企业未找到</div>;

  return (
    <div>
      <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/companies')} style={{ marginBottom: 16 }}>
        返回列表
      </Button>

      <Card>
        <Descriptions title={company.name_cn} column={2}>
          <Descriptions.Item label="英文名称">{company.name}</Descriptions.Item>
          <Descriptions.Item label="类型">{company.is_competitor ? '竞品' : '我方（双杰电气）'}</Descriptions.Item>
          <Descriptions.Item label="描述" span={2}>{company.description}</Descriptions.Item>
          {company.website && (
            <Descriptions.Item label="网站" span={2}>
              <a href={company.website} target="_blank">{company.website}</a>
            </Descriptions.Item>
          )}
        </Descriptions>
      </Card>

      <Card title="产品列表" style={{ marginTop: 16 }}
        extra={<Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>添加产品</Button>}>
        <Table
          dataSource={products}
          rowKey="id"
          pagination={false}
          columns={[
            { title: '产品名称', dataIndex: 'name_cn' },
            { title: '类别', dataIndex: 'category', width: 100, render: (c: string) => c ? <Tag>{c}</Tag> : '-' },
            {
              title: '技术参数', dataIndex: 'technical_params', width: 300, ellipsis: true,
              render: (p: Record<string, string>) => p ? Object.entries(p).map(([k, v]) => `${k}:${v}`).join(' | ') : '-',
            },
            {
              title: '认证资质', dataIndex: 'certifications', width: 200,
              render: (certs: string[]) => certs?.map((c) => <Tag key={c} color="blue">{c}</Tag>),
            },
            {
              title: '操作', width: 80,
              render: (_: unknown, record: Product) => (
                <Button type="link" danger onClick={() => handleDeleteProduct(record.id)}>删除</Button>
              ),
            },
          ]}
          expandable={{
            expandedRowRender: (record: Product) => (
              <div style={{ padding: 16, background: '#fafafa' }}>
                <h4>技术参数详情</h4>
                <Descriptions column={2} size="small">
                  {record.technical_params && Object.entries(record.technical_params).map(([k, v]) => (
                    <Descriptions.Item key={k} label={k}>{v}</Descriptions.Item>
                  ))}
                </Descriptions>
                {record.description && (
                  <>
                    <h4 style={{ marginTop: 12 }}>产品描述</h4>
                    <p>{record.description}</p>
                  </>
                )}
              </div>
            ),
          }}
        />
      </Card>

      <Modal title="添加产品" open={modalOpen} onOk={handleAddProduct} onCancel={() => setModalOpen(false)}>
        <Form form={form} layout="vertical">
          <Form.Item name="name_cn" label="中文名称" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="name" label="英文名称" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="category" label="产品类别">
            <Input />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={3} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
