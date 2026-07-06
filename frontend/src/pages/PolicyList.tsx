import { useEffect, useState } from 'react';
import { Table, Tag, Button, Input, Select, DatePicker, Space, Modal, Form, message } from 'antd';
import { PlusOutlined, SearchOutlined, LinkOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import dayjs from 'dayjs';
import { fetchPolicies, createPolicy, type PolicyFilter } from '../api/policies';
import type { Policy } from '../models/types';

const { RangePicker } = DatePicker;

export default function PolicyList() {
  const [policies, setPolicies] = useState<Policy[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [filter, setFilter] = useState<PolicyFilter>({ page_size: 20 });
  const [modalOpen, setModalOpen] = useState(false);
  const [form] = Form.useForm();
  const navigate = useNavigate();

  const load = async () => {
    try {
      const res = await fetchPolicies({ ...filter, page });
      setPolicies(res.items);
      setTotal(res.total);
    } catch { message.error('加载政策列表失败'); }
  };

  useEffect(() => { load(); }, [page, filter]);

  const handleCreate = async () => {
    const vals = await form.validateFields();
    await createPolicy({ ...vals, publish_date: vals.publish_date.format('YYYY-MM-DD') });
    message.success('政策添加成功');
    setModalOpen(false);
    form.resetFields();
    load();
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <h2>政策管理</h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>添加政策</Button>
      </div>

      <Space style={{ marginBottom: 16 }} wrap>
        <Input
          placeholder="搜索政策关键词"
          prefix={<SearchOutlined />}
          style={{ width: 240 }}
          allowClear
          onChange={(e) => setFilter({ ...filter, keyword: e.target.value || undefined })}
        />
        <Select
          placeholder="发布机构"
          style={{ width: 140 }}
          allowClear
          options={[
            { value: '国家发改委', label: '国家发改委' },
            { value: '国家能源局', label: '国家能源局' },
          ]}
          onChange={(v) => setFilter({ ...filter, issuing_body: v })}
        />
        <RangePicker
          onChange={(dates) => setFilter({
            ...filter,
            date_from: dates?.[0]?.format('YYYY-MM-DD'),
            date_to: dates?.[1]?.format('YYYY-MM-DD'),
          })}
        />
      </Space>

      <Table
        dataSource={policies}
        rowKey="id"
        pagination={{ current: page, total, pageSize: 20, onChange: setPage }}
        onRow={(r) => ({ onClick: () => navigate(`/policies/${r.id}`), style: { cursor: 'pointer' } })}
        columns={[
          { title: '标题', dataIndex: 'title', ellipsis: true },
          { title: '发布机构', dataIndex: 'issuing_body', width: 110 },
          { title: '分类', dataIndex: 'category', width: 100, render: (c: string) => c ? <Tag>{c}</Tag> : '-' },
          { title: '发布日期', dataIndex: 'publish_date', width: 110 },
          {
            title: '来源', dataIndex: 'source_url', width: 80,
            render: (url: string) => url ? (
              <a href={url} target="_blank" onClick={(e) => e.stopPropagation()}>
                <LinkOutlined /> 原文
              </a>
            ) : '-',
          },
        ]}
      />

      <Modal title="添加政策" open={modalOpen} onOk={handleCreate} onCancel={() => setModalOpen(false)}>
        <Form form={form} layout="vertical">
          <Form.Item name="title" label="标题" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="issuing_body" label="发布机构" rules={[{ required: true }]}>
            <Select options={[
              { value: '国家发改委', label: '国家发改委' },
              { value: '国家能源局', label: '国家能源局' },
            ]} />
          </Form.Item>
          <Form.Item name="publish_date" label="发布日期" rules={[{ required: true }]}>
            <DatePicker style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="source_url" label="来源链接">
            <Input />
          </Form.Item>
          <Form.Item name="content" label="正文内容" rules={[{ required: true }]}>
            <Input.TextArea rows={6} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
