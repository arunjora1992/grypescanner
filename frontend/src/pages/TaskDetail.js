import { useState, useEffect, useRef } from 'react';
import { useParams, Link } from 'react-router-dom';
import api from '../utils/api';
import toast from 'react-hot-toast';
import { ArrowLeft, Download, Server, AlertTriangle } from 'lucide-react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend, BarChart, Bar, XAxis, YAxis, CartesianGrid } from 'recharts';

function TaskDetail() {
  const { taskId } = useParams();
  const [task, setTask] = useState(null);
  const [events, setEvents] = useState([]);
  const [vulns, setVulns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [lastTs, setLastTs] = useState(0);
  const logEndRef = useRef(null);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    fetchTask();
    fetchEvents();
    fetchVulns();

    const eventInterval = setInterval(fetchEvents, 2000);
    return () => clearInterval(eventInterval);
  }, [taskId]);

  useEffect(() => {
    // Auto-scroll log
    logEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [events]);

  const fetchTask = async () => {
    try {
      const response = await api.get(`/tasks/${taskId}`);
      setTask(response.data);
    } catch (error) {
      toast.error('Failed to fetch task details');
    } finally {
      setLoading(false);
    }
  };

  const fetchEvents = async () => {
    try {
      const response = await api.get(`/tasks/${taskId}/events`, {
        params: lastTs > 0 ? { since: lastTs } : {}
      });
      
      if (response.data.length > 0) {
        setEvents(prev => [...prev, ...response.data]);
        setLastTs(Math.max(...response.data.map(e => e.ts)));
        
        // Check if scan complete
        const scanComplete = response.data.find(e => e.level === 'SCAN_COMPLETE');
        if (scanComplete) {
          fetchTask();
          fetchVulns();
        }
      }
    } catch (error) {
      console.error('Failed to fetch events:', error);
    }
  };

  const fetchVulns = async () => {
    try {
      const response = await api.get(`/tasks/${taskId}/vulns`);
      setVulns(response.data.rows || []);
    } catch (error) {
      console.error('Failed to fetch vulnerabilities:', error);
    }
  };

  const getSeverityColor = (severity) => {
    const colors = {
      Critical: '#ef4444',
      High: '#f97316',
      Medium: '#eab308',
      Low: '#84cc16',
      Negligible: '#06b6d4',
      Unknown: '#6b7280'
    };
    return colors[severity] || '#6b7280';
  };

  const getSeverityBadge = (severity) => {
    const badges = {
      Critical: 'bg-red-500/20 text-red-400 border-red-500/30',
      High: 'bg-orange-500/20 text-orange-400 border-orange-500/30',
      Medium: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30',
      Low: 'bg-green-500/20 text-green-400 border-green-500/30',
      Negligible: 'bg-cyan-500/20 text-cyan-400 border-cyan-500/30',
      Unknown: 'bg-gray-500/20 text-gray-400 border-gray-500/30'
    };
    return badges[severity] || badges.Unknown;
  };

  const getLevelColor = (level) => {
    const colors = {
      INFO: 'text-blue-400',
      WARN: 'text-yellow-400',
      ERROR: 'text-red-400',
      GRYPE: 'text-purple-400',
      SCAN_COMPLETE: 'text-green-400'
    };
    return colors[level] || 'text-gray-400';
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-500"></div>
      </div>
    );
  }

  if (!task) {
    return <div className="text-white">Task not found</div>;
  }

  const meta = task.meta || {};
  const results = meta.results || [];
  const severityTotal = meta.severity_total || {};

  const chartData = [
    { name: 'Critical', value: severityTotal.Critical || 0, color: '#ef4444' },
    { name: 'High', value: severityTotal.High || 0, color: '#f97316' },
    { name: 'Medium', value: severityTotal.Medium || 0, color: '#eab308' },
    { name: 'Low', value: severityTotal.Low || 0, color: '#84cc16' },
    { name: 'Negligible', value: severityTotal.Negligible || 0, color: '#06b6d4' },
  ].filter(item => item.value > 0);

  const hostData = results.map(r => ({
    host: r.host,
    ...r.severity
  }));

  const filteredVulns = filter === 'all' ? vulns : vulns.filter(v => v.severity === filter);

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <Link
            to="/"
            className="p-2 hover:bg-gray-800 rounded-lg transition-colors"
          >
            <ArrowLeft className="w-5 h-5 text-gray-400" />
          </Link>
          <div>
            <h1 className="text-3xl font-bold text-white">{task.prefix}</h1>
            <p className="text-gray-400">
              Created {new Date(task.created_at).toLocaleString()} • {task.targets.length} target(s)
            </p>
          </div>
        </div>
        <span className={`px-4 py-2 rounded-lg font-medium ${
          task.status === 'finished' ? 'bg-green-500/20 text-green-400' :
          task.status === 'running' ? 'bg-blue-500/20 text-blue-400' :
          'bg-yellow-500/20 text-yellow-400'
        }`}>
          {task.status}
        </span>
      </div>

      {/* Stats and Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Live Log */}
        <div className="glass rounded-xl p-6">
          <h3 className="text-xl font-semibold text-white mb-4">Live Scan Log</h3>
          <div className="bg-gray-900/50 rounded-lg p-4 h-80 overflow-y-auto font-mono text-sm">
            {events.map((event, index) => (
              <div key={index} className="mb-1">
                <span className={`font-semibold ${getLevelColor(event.level)}`}>
                  [{event.level}]
                </span>{' '}
                <span className="text-gray-300">{event.message}</span>
              </div>
            ))}
            <div ref={logEndRef} />
          </div>
        </div>

        {/* Severity Chart */}
        <div className="glass rounded-xl p-6">
          <h3 className="text-xl font-semibold text-white mb-4">Severity Distribution</h3>
          {chartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={chartData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={100}
                  paddingAngle={5}
                  dataKey="value"
                  label
                >
                  {chartData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'rgba(15, 23, 42, 0.95)',
                    border: '1px solid rgba(71, 85, 105, 0.5)',
                    borderRadius: '0.5rem',
                    color: '#f1f5f9'
                  }}
                />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-80 flex items-center justify-center text-gray-400">
              {task.status === 'finished' ? 'No vulnerabilities found' : 'Waiting for scan to complete...'}
            </div>
          )}
        </div>
      </div>

      {/* Per-Host Results */}
      {results.length > 0 && (
        <div className="glass rounded-xl p-6">
          <h3 className="text-xl font-semibold text-white mb-4">Per-Host Results</h3>
          <div className="space-y-3">
            {results.map((result, index) => (
              <div key={index} className="p-4 bg-gray-800/50 rounded-lg border border-gray-700">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center space-x-3">
                    <Server className="w-5 h-5 text-purple-400" />
                    <span className="text-white font-medium">{result.host}</span>
                  </div>
                  <span className={`px-3 py-1 rounded text-sm ${
                    result.ok ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'
                  }`}>
                    {result.ok ? 'Success' : 'Failed'}
                  </span>
                </div>
                {result.ok && result.severity && (
                  <div className="flex flex-wrap gap-3">
                    {Object.entries(result.severity).map(([sev, count]) => (
                      count > 0 && (
                        <span key={sev} className={`px-3 py-1 rounded text-sm border ${getSeverityBadge(sev)}`}>
                          {sev}: {count}
                        </span>
                      )
                    ))}
                  </div>
                )}
                {!result.ok && result.error && (
                  <p className="text-red-400 text-sm">Error: {result.error}</p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Vulnerabilities Table */}
      {vulns.length > 0 && (
        <div className="glass rounded-xl p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-xl font-semibold text-white">
              Vulnerabilities ({filteredVulns.length})
            </h3>
            <div className="flex items-center space-x-2">
              <select
                value={filter}
                onChange={(e) => setFilter(e.target.value)}
                className="px-4 py-2 bg-gray-800 border border-gray-700 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-purple-500"
              >
                <option value="all">All Severities</option>
                <option value="Critical">Critical</option>
                <option value="High">High</option>
                <option value="Medium">Medium</option>
                <option value="Low">Low</option>
              </select>
            </div>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-700">
                  <th className="px-4 py-3 text-left text-sm font-medium text-gray-400">Host</th>
                  <th className="px-4 py-3 text-left text-sm font-medium text-gray-400">Severity</th>
                  <th className="px-4 py-3 text-left text-sm font-medium text-gray-400">Package</th>
                  <th className="px-4 py-3 text-left text-sm font-medium text-gray-400">Version</th>
                  <th className="px-4 py-3 text-left text-sm font-medium text-gray-400">Fix Version</th>
                  <th className="px-4 py-3 text-left text-sm font-medium text-gray-400">CVE</th>
                </tr>
              </thead>
              <tbody>
                {filteredVulns.map((vuln, index) => (
                  <tr key={index} className="border-b border-gray-800 hover:bg-gray-800/50">
                    <td className="px-4 py-3 text-sm text-gray-300">{vuln.host}</td>
                    <td className="px-4 py-3">
                      <span className={`px-2 py-1 rounded text-xs border ${getSeverityBadge(vuln.severity)}`}>
                        {vuln.severity}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-300">{vuln.package}</td>
                    <td className="px-4 py-3 text-sm text-gray-400">{vuln.version}</td>
                    <td className="px-4 py-3 text-sm text-green-400">{vuln.fix_version || 'N/A'}</td>
                    <td className="px-4 py-3 text-sm text-blue-400">{vuln.cve}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

export default TaskDetail;
