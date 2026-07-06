import { useEffect, useState } from 'react';
import { Row, Col, Card, Statistic, Table, Tag } from 'antd';
import {
  FileTextOutlined, TeamOutlined, ToolOutlined,
  LinkOutlined, ArrowUpOutlined,
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { fetchDashboardStats } from '../api/analysis';
import { fetchPolicies } from '../api/policies';
import { fetchMatches } from '../api/matches';
import type { DashboardStats, Policy, PolicyMatch } from '../models/types';
import dayjs from 'dayjs';

export default function Dashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [recentPolicies, setRecentPolicies] = useState<Policy[]>([]);
  const [recentMatches, setRecentMatches] = useState<PolicyMatch[]>([]);
  const navigate = useNavigate();

  useEffect(() => {
    fetchDashboardStats().then(setStats);
    fetchPolicies({ page_size: 5 }).then((r) => setRecentPolicies(r.items));
    fetchMatches({ page_size: 5 }).then((r) => setRecentMatches(r.items));
  }, []);

  return (
    <div>
      <h2 style={{ marginBottom: 24 }}>系统概览</h2>
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={4}>
          <Card><Statistic title="政策总数" value={stats?.total_policies || 0} prefix={<FileTextOutlined />} /></Card>
        </Col>
        <Col span={4}>
          <Card><Statistic title="企业" value={stats?.total_companies || 0} prefix={<TeamOutlined />} /></Card>
        </Col>
        <Col span={4}>
          <Card><Statistic title="产品" value={stats?.total_products || 0} prefix={<ToolOutlined />} /></Card>
        </Col>
        <Col span={4}>
          <Card><Statistic title="匹配结果" value={stats?.total_matches || 0} prefix={<LinkOutlined />} /></Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="近30天新增政策"
              value={stats?.recent_policies || 0}
              prefix={<ArrowUpOutlined />}
              valueStyle={{ color: '#3f8600' }}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={16}>
        <Col span={12}>
          <Card title="最新政策" extra={<a onClick={() => navigate('/policies')}>查看全部</a>}>
            <Table
              dataSource={recentPolicies}
              rowKey="id"
              size="small"
              pagination={false}
              onRow={(r) => ({ onClick: () => navigate(`/policies/${r.id}`), style: { cursor: 'pointer' } })}
              columns={[
                { title: '标题', dataIndex: 'title', ellipsis: true, render: (t: string) => t?.length > 30 ? t.slice(0, 30) + '...' : t },
                { title: '来源', dataIndex: 'issuing_body', width: 100 },
                { title: '日期', dataIndex: 'publish_date', width: 100, render: (d: string) => d ? dayjs(d).format('MM-DD') : '-' },
              ]}
            />
          </Card>
        </Col>
        <Col span={12}>
          <Card title="最新匹配" extra={<a onClick={() => navigate('/matches')}>查看全部</a>}>
            <Table
              dataSource={recentMatches}
              rowKey="id"
              size="small"
              pagination={false}
              columns={[
                { title: '政策', dataIndex: ['policy', 'title'], ellipsis: true, render: (t: string) => t?.length > 20 ? t.slice(0, 20) + '...' : t },
                { title: '匹配度', dataIndex: 'relevance_score', width: 90, render: (s: number) => {
                  const color = s >= 0.7 ? 'green' : s >= 0.5 ? 'orange' : 'red';
                  return <Tag color={color}>{(s * 100).toFixed(0)}%</Tag>;
                }},
              ]}
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
}
