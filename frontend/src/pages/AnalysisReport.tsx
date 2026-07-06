import { useEffect, useState } from 'react';
import { Card, Table, Tag, Progress, Spin, Row, Col, message } from 'antd';
import { fetchLandscape } from '../api/analysis';
import type { LandscapeItem } from '../models/types';

export default function AnalysisReport() {
  const [landscape, setLandscape] = useState<LandscapeItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchLandscape()
      .then((res) => setLandscape(res.items))
      .catch(() => message.error('加载竞争态势失败'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;

  const maxScore = Math.max(...landscape.map((l) => l.total_match_score), 1);

  return (
    <div>
      <h2 style={{ marginBottom: 24 }}>竞争态势分析</h2>

      <Row gutter={16} style={{ marginBottom: 24 }}>
        {landscape.map((item) => (
          <Col span={6} key={item.company_id}>
            <Card>
              <h3 style={{ margin: 0, marginBottom: 16 }}>{item.company_name}</h3>
              <div style={{ marginBottom: 12 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span>政策匹配总分</span>
                  <Tag color="blue">{item.total_match_score.toFixed(2)}</Tag>
                </div>
                <Progress
                  percent={Math.round((item.total_match_score / maxScore) * 100)}
                  size="small"
                  status={item.total_match_score === maxScore ? 'active' : 'normal'}
                />
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 13, color: '#666' }}>
                <span>覆盖政策数: {item.policy_coverage}</span>
                <span>平均分: {item.avg_score.toFixed(2)}</span>
              </div>
            </Card>
          </Col>
        ))}
      </Row>

      <Card title="企业政策匹配排名">
        <Table
          dataSource={landscape}
          rowKey="company_id"
          pagination={false}
          columns={[
            { title: '排名', width: 60, render: (_: unknown, __: unknown, i: number) => i + 1 },
            { title: '企业名称', dataIndex: 'company_name' },
            {
              title: '匹配总分', dataIndex: 'total_match_score', sorter: (a: LandscapeItem, b: LandscapeItem) => a.total_match_score - b.total_match_score,
              render: (s: number) => <Tag color="blue">{s.toFixed(2)}</Tag>,
            },
            {
              title: '政策覆盖率', dataIndex: 'policy_coverage',
              render: (c: number) => <Tag color="cyan">{c} 条</Tag>,
            },
            {
              title: '平均分', dataIndex: 'avg_score',
              render: (s: number) => {
                const color = s >= 0.7 ? 'green' : s >= 0.5 ? 'orange' : 'red';
                return <Tag color={color}>{(s * 100).toFixed(0)}%</Tag>;
              },
            },
            {
              title: '相对领先', render: (_: unknown, record: LandscapeItem, index: number) => {
                if (index === 0) return <Tag color="gold">领先</Tag>;
                const leaderPct = landscape[0].total_match_score > 0
                  ? Math.round((record.total_match_score / landscape[0].total_match_score) * 100)
                  : 0;
                return <span>{leaderPct}%</span>;
              },
            },
          ]}
        />
      </Card>
    </div>
  );
}
