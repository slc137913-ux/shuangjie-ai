import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Tag, Descriptions, Table, Button, Spin, Typography, Divider } from 'antd';
import { ArrowLeftOutlined, LinkOutlined } from '@ant-design/icons';
import dayjs from 'dayjs';
import { fetchPolicy } from '../api/policies';
import { fetchMatches } from '../api/matches';
import type { Policy, PolicyMatch } from '../models/types';

const { Title, Paragraph } = Typography;

const scoreColor = (s: number) => s >= 0.7 ? 'green' : s >= 0.5 ? 'orange' : 'red';

export default function PolicyDetail() {
  const { id } = useParams<{ id: string }>();
  const [policy, setPolicy] = useState<Policy | null>(null);
  const [matches, setMatches] = useState<PolicyMatch[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    Promise.all([
      fetchPolicy(Number(id)),
      fetchMatches({ policy_id: Number(id), page_size: 50 }),
    ]).then(([p, m]) => {
      setPolicy(p);
      setMatches(m.items);
    }).finally(() => setLoading(false));
  }, [id]);

  if (loading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  if (!policy) return <div>政策未找到</div>;

  return (
    <div>
      <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/policies')} style={{ marginBottom: 16 }}>
        返回列表
      </Button>

      <Card>
        <Title level={3}>{policy.title}</Title>
        <Descriptions column={3} size="small">
          <Descriptions.Item label="发布机构">{policy.issuing_body}</Descriptions.Item>
          <Descriptions.Item label="发布日期">{dayjs(policy.publish_date).format('YYYY年MM月DD日')}</Descriptions.Item>
          <Descriptions.Item label="分类">
            {policy.category ? <Tag color="blue">{policy.category}</Tag> : '-'}
          </Descriptions.Item>
        </Descriptions>

        {policy.source_url && (
          <div style={{ margin: '12px 0' }}>
            <a href={policy.source_url} target="_blank" rel="noopener noreferrer">
              <LinkOutlined /> 查看原文：{policy.source_url}
            </a>
          </div>
        )}

        <Divider />

        {policy.summary && (
          <>
            <Title level={5}>政策摘要</Title>
            <Paragraph style={{ background: '#f6f8fa', padding: 12, borderRadius: 6 }}>
              {policy.summary}
            </Paragraph>
            <Divider />
          </>
        )}

        <Title level={5}>政策全文</Title>
        <div style={{ maxHeight: 600, overflow: 'auto', background: '#fafafa', padding: 16, borderRadius: 6, whiteSpace: 'pre-wrap', fontSize: 14, lineHeight: 1.8 }}>
          {policy.content}
        </div>
      </Card>

      {matches.length > 0 && (
        <Card title={`匹配结果 (${matches.length})`} style={{ marginTop: 16 }}>
          <Table
            dataSource={matches}
            rowKey="id"
            pagination={false}
            columns={[
              {
                title: '公司', dataIndex: ['product', 'company', 'name_cn'], width: 120,
              },
              {
                title: '产品', dataIndex: ['product', 'name_cn'], width: 180,
              },
              {
                title: '匹配度', dataIndex: 'relevance_score', width: 90,
                render: (s: number) => (
                  <Tag color={scoreColor(s)} style={{ fontSize: 14, fontWeight: 600 }}>
                    {(s * 100).toFixed(0)}%
                  </Tag>
                ),
              },
              {
                title: '匹配关键词', dataIndex: 'matched_keywords', width: 200,
                render: (kws: string[]) => kws?.map((kw) => <Tag key={kw}>{kw}</Tag>),
              },
            ]}
            expandable={{
              expandedRowRender: (record: PolicyMatch) => (
                <div style={{ padding: 16, background: '#fafafa' }}>
                  <strong>LLM分析：</strong>
                  <p style={{ marginTop: 8, whiteSpace: 'pre-wrap', lineHeight: 1.6 }}>
                    {record.match_explanation || '暂无详细分析'}
                  </p>
                  <div style={{ marginTop: 8, color: '#888' }}>
                    匹配方式：{record.match_type === 'auto' ? '自动' : '手动'}
                  </div>
                </div>
              ),
            }}
          />
        </Card>
      )}
    </div>
  );
}
