import { useEffect, useState } from 'react';
import { Table, Button, Modal, Form, Input, Switch, message } from 'antd';
import { PlusOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { fetchCompanies, createCompany } from '../api/companies';
import type { Company } from '../models/types';

export default function CompanyList() {
  const [companies, setCompanies] = useState<Company[]>([]);
  const [modalOpen, setModalOpen] = useState(false);
  const [form] = Form.useForm();
  const navigate = useNavigate();

  const load = async () => {
    try {
      const res = await fetchCompanies();
      setCompanies(res.items);
    } catch { message.error('加载企业列表失败'); }
  };
  useEffect(() => { load(); }, []);

  const handleCreate = async () => {
    const vals = await form.validateFields();
    await createCompany(vals);
    message.success('企业添加成功');
    setModalOpen(false);
    form.resetFields();
    load();
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <h2>企业管理</h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>添加企业</Button>
      </div>

      <Table
        dataSource={companies}
        rowKey="id"
        onRow={(r) => ({ onClick: () => navigate(`/companies/${r.id}`), style: { cursor: 'pointer' } })}
        columns={[
          { title: '企业名称', dataIndex: 'name_cn' },
          { title: '英文名', dataIndex: 'name', ellipsis: true },
          { title: '类型', dataIndex: 'is_competitor', width: 80, render: (v: boolean) => v ? '竞品' : '我方' },
          { title: '产品数', dataIndex: ['products', 'length'], width: 80 },
          { title: '网站', dataIndex: 'website', ellipsis: true },
        ]}
      />

      <Modal title="添加企业" open={modalOpen} onOk={handleCreate} onCancel={() => setModalOpen(false)}>
        <Form form={form} layout="vertical">
          <Form.Item name="name_cn" label="中文名称" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="name" label="英文名称" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={3} />
          </Form.Item>
          <Form.Item name="website" label="网站">
            <Input />
          </Form.Item>
          <Form.Item name="is_competitor" label="是否竞品" valuePropName="checked" initialValue={true}>
            <Switch />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
