import { useEffect, useState } from 'react';
import { Card, Row, Col, Button, Tag, Statistic, message, Spin } from 'antd';
import { CloudDownloadOutlined, ReloadOutlined } from '@ant-design/icons';
import apiClient from '../api/client';
import type { CrawlSource } from '../models/types';

function triggerCrawl(source: string) {
  return apiClient.post(`/crawl/trigger/${source}`);
}

function fetchStatus(): Promise<{ sources: CrawlSource[] }> {
  return apiClient.get('/crawl/status').then((r) => r.data);
}

const sourceLabels: Record<string, string> = {
  ndrc: '国家发改委 (NDRC)',
  nea: '国家能源局 (NEA)',
};

const statusColors: Record<string, string> = {
  idle: 'default',
  pending: 'processing',
  running: 'processing',
  success: 'success',
  error: 'error',
};

export default function CrawlSettings() {
  const [sources, setSources] = useState<CrawlSource[]>([]);
  const [loading, setLoading] = useState(true);
  const [triggering, setTriggering] = useState<string | null>(null);

  const load = async () => {
    try {
      const res = await fetchStatus();
      setSources(res.sources);
    } catch { message.error('加载采集状态失败'); }
    setLoading(false);
  };
  useEffect(() => { load(); }, []);

  const handleTrigger = async (source: string) => {
    setTriggering(source);
    try {
      await triggerCrawl(source);
      message.success(`已触发 ${sourceLabels[source] || source} 采集`);
      load();
    } catch { message.error('触发采集失败'); }
    setTriggering(null);
  };

  if (loading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <h2>数据采集管理</h2>
        <Button icon={<ReloadOutlined />} onClick={load}>刷新状态</Button>
      </div>

      <Row gutter={16}>
        {sources.map((source) => (
          <Col span={8} key={source.source}>
            <Card
              title={sourceLabels[source.source] || source.source}
              extra={<Tag color={statusColors[source.status] || 'default'}>{source.status}</Tag>}
            >
              <Statistic
                title="已采集条目"
                value={source.items_found}
                suffix="条"
              />
              <div style={{ marginTop: 16, color: '#888', fontSize: 13 }}>
                上次运行：{source.last_run || '从未运行'}
              </div>
              <Button
                type="primary"
                icon={<CloudDownloadOutlined />}
                loading={triggering === source.source}
                onClick={() => handleTrigger(source.source)}
                style={{ marginTop: 12 }}
                block
              >
                立即采集
              </Button>
            </Card>
          </Col>
        ))}
        <Col span={8}>
          <Card title="全部数据源">
            <div style={{ textAlign: 'center', padding: '20px 0' }}>
              <Button
                type="primary"
                icon={<CloudDownloadOutlined />}
                loading={triggering === 'all'}
                onClick={() => handleTrigger('all')}
                size="large"
                block
              >
                采集全部
              </Button>
              <p style={{ marginTop: 12, color: '#888' }}>
                采集后将自动执行语义匹配
              </p>
            </div>
          </Card>
        </Col>
      </Row>
    </div>
  );
}
