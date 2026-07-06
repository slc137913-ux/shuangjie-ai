import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ConfigProvider } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import theme from './styles/theme';
import AppLayout from './components/layout/AppLayout';
import Dashboard from './pages/Dashboard';
import PolicyList from './pages/PolicyList';
import PolicyDetail from './pages/PolicyDetail';
import CompanyList from './pages/CompanyList';
import CompanyDetail from './pages/CompanyDetail';
import MatchResults from './pages/MatchResults';
import AnalysisReport from './pages/AnalysisReport';
import CrawlSettings from './pages/CrawlSettings';

export default function App() {
  return (
    <ConfigProvider theme={theme} locale={zhCN}>
      <BrowserRouter>
        <Routes>
          <Route element={<AppLayout />}>
            <Route path="/" element={<Dashboard />} />
            <Route path="/policies" element={<PolicyList />} />
            <Route path="/policies/:id" element={<PolicyDetail />} />
            <Route path="/companies" element={<CompanyList />} />
            <Route path="/companies/:id" element={<CompanyDetail />} />
            <Route path="/matches" element={<MatchResults />} />
            <Route path="/analysis/landscape" element={<AnalysisReport />} />
            <Route path="/crawl" element={<CrawlSettings />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </ConfigProvider>
  );
}
