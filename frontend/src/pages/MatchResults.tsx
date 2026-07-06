import { useEffect, useState } from 'react';
import { Table, Tag, Select, InputNumber, Button, message, Space, Card } from 'antd';
import { PlayCircleOutlined } from '@ant-design/icons';
import { fetchMatches, feedbackMatch, runAllMatches, type MatchFilter } from '../api/matches';
import type { PolicyMatch } from '../models/types';

const scoreColor = (s: number) => s >= 0.7 ? 'green' : s >= 0.5 ? 'orange' : 'red';

export default function MatchResults() {
  const [matches, setMatches] = useState<PolicyMatch[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [filter, setFilter] = useState<MatchFilter>({ page_size: 20 });
  const [running, setRunning] = useState(false);

  const load = async () => {
    try {
      const res = await fetchMatches({ ...filter, page });
      setMatches(res.items);
      setTotal(res.total);
    } catch { message.error('加载匹配结果失败'); }
  };

  useEffect(() => { load(); }, [page, filter]);

  const handleFeedback = async (id: number, fb: string) => {
    await feedbackMatch(id, fb);
    message.success('反馈已提交');
    load();
  };

  const handleRunAll = async () => {
    setRunning(true);
    try {
      const res = await runAllMatches();
      message.success(`处理 ${res.policies_processed} 条政策，创建 ${res.matches_created} 个匹配`);
      load();
    } catch { message.error('运行匹配失败'); }
    setRunning(false);
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <h2>匹配结果</h2>
        <Button type="primary" icon={<PlayCircleOutlined />} loading={running} onClick={handleRunAll}>
          运行全量匹配
        </Button>
      </div>

      <Space style={{ marginBottom: 16 }} wrap>
        <Select
          placeholder="最低匹配度"
          style={{ width: 140 }}
          allowClear
          onChange={(v) => setFilter({ ...filter, min_score: v })}
          options={[
            { value: 0.7, label: '≥ 70% (高)' },
            { value: 0.5, label: '≥ 50% (中)' },
            { value: 0.35, label: '≥ 35% (低)' },
          ]}
        />
        <Select
          placeholder="反馈状态"
          style={{ width: 140 }}
          allowClear
          onChange={(v) => setFilter({ ...filter, feedback: v })}
          options={[
            { value: 'accepted', label: '已接受' },
            { value: 'rejected', label: '已拒绝' },
          ]}
        />
      </Space>

      <Table
        dataSource={matches}
        rowKey="id"
        pagination={{ current: page, total, pageSize: 20, onChange: setPage }}
        columns={[
          { title: '政策标题', dataIndex: ['policy', 'title'], ellipsis: true, width: 250 },
          { title: '公司', dataIndex: ['product', 'company', 'name_cn'], width: 100 },
          { title: '产品', dataIndex: ['product', 'name_cn'], width: 150 },
          {
            title: '匹配度', dataIndex: 'relevance_score', width: 90, sorter: (a: PolicyMatch, b: PolicyMatch) => a.relevance_score - b.relevance_score,
            render: (s: number) => (
              <Tag color={scoreColor(s)} style={{ fontSize: 14, fontWeight: 600 }}>
                {(s * 100).toFixed(0)}%
              </Tag>
            ),
          },
          {
            title: '关键词', dataIndex: 'matched_keywords', width: 160,
            render: (kws: string[]) => kws?.map((kw) => <Tag key={kw} color="purple">{kw}</Tag>),
          },
          {
            title: '反馈', width: 140,
            render: (_: unknown, record: PolicyMatch) => (
              <Space>
                {record.user_feedback === 'accepted' ? <Tag color="green">已接受</Tag> :
                 record.user_feedback === 'rejected' ? <Tag color="red">已拒绝</Tag> : (
                  <>
                    <Button size="small" type="link" onClick={() => handleFeedback(record.id, 'accepted')}>接受</Button>
                    <Button size="small" type="link" danger onClick={() => handleFeedback(record.id, 'rejected')}>拒绝</Button>
                  </>
                )}
              </Space>
            ),
          },
        ]}
        expandable={{
          expandedRowRender: (record: PolicyMatch) => (
            <Card size="small" style={{ background: '#fafafa' }}>
              <strong>LLM匹配分析：</strong>
              <p style={{ marginTop: 8, whiteSpace: 'pre-wrap', lineHeight: 1.6 }}>
                {record.match_explanation || '暂无详细分析内容'}
              </p>
              {record.matched_keywords && record.matched_keywords.length > 0 && (
                <div style={{ marginTop: 8 }}>
                  <strong>匹配关键词：</strong>
                  {record.matched_keywords.map((kw) => <Tag key={kw} color="purple">{kw}</Tag>)}
                </div>
              )}
            </Card>
          ),
        }}
      />
    </div>
  );
}
