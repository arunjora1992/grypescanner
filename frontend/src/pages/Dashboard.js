import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../utils/api';
import toast from 'react-hot-toast';
import { 
  Activity, 
  Shield, 
  AlertTriangle, 
  CheckCircle,
  Clock,
  ArrowRight
} from 'lucide-react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';

function Dashboard() {
  const [stats, setStats] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000); // Refresh every 5 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchData = async () => {
    try {
      const [statsRes, tasksRes] = await Promise.all([
        api.get('/stats'),
        api.get('/tasks?limit=10')
      ]);
      setStats(statsRes.data);
      setTasks(tasksRes.data);
    } catch (error) {
      toast.error('Failed to fetch dashboard data');
    } finally {
      setLoading(false);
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

  const getStatusBadge = (status) => {
    const badges = {
      finished: 'bg-green-500/20 text-green-400 border-green-500/30',
      running: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
      queued: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30',
      failed: 'bg-red-500/20 text-red-400 border-red-500/30'
    };
    return badges[status] || badges.queued;
  };

  const chartData = stats ? [
    { name: 'Critical', value: stats.critical_count, color: '#ef4444' },
    { name: 'High', value: stats.high_count, color: '#f97316' },
    { name: 'Medium', value: stats.medium_count, color: '#eab308' },
  ].filter(item => item.value > 0) : [];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-500"></div>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white mb-2">Dashboard</h1>
        <p className="text-gray-400">Overview of your vulnerability scans</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="glass rounded-xl p-6 hover:scale-105 transition-transform">
          <div className="flex items-center justify-between mb-4">
            <div className="w-12 h-12 bg-blue-500/20 rounded-lg flex items-center justify-center">
              <Shield className="w-6 h-6 text-blue-400" />
            </div>
            <span className="text-sm text-gray-400">Total</span>
          </div>
          <h3 className="text-3xl font-bold text-white mb-1">{stats?.total_scans || 0}</h3>
          <p className="text-gray-400 text-sm">Scans Completed</p>
        </div>

        <div className="glass rounded-xl p-6 hover:scale-105 transition-transform">
          <div className="flex items-center justify-between mb-4">
            <div className="w-12 h-12 bg-purple-500/20 rounded-lg flex items-center justify-center">
              <Activity className="w-6 h-6 text-purple-400" />
            </div>
            <span className="text-sm text-gray-400">Active</span>
          </div>
          <h3 className="text-3xl font-bold text-white mb-1">{stats?.active_scans || 0}</h3>
          <p className="text-gray-400 text-sm">Running Scans</p>
        </div>

        <div className="glass rounded-xl p-6 hover:scale-105 transition-transform">
          <div className="flex items-center justify-between mb-4">
            <div className="w-12 h-12 bg-red-500/20 rounded-lg flex items-center justify-center">
              <AlertTriangle className="w-6 h-6 text-red-400" />
            </div>
            <span className="text-sm text-gray-400">Critical</span>
          </div>
          <h3 className="text-3xl font-bold text-white mb-1">{stats?.critical_count || 0}</h3>
          <p className="text-gray-400 text-sm">Vulnerabilities</p>
        </div>

        <div className="glass rounded-xl p-6 hover:scale-105 transition-transform">
          <div className="flex items-center justify-between mb-4">
            <div className="w-12 h-12 bg-orange-500/20 rounded-lg flex items-center justify-center">
              <AlertTriangle className="w-6 h-6 text-orange-400" />
            </div>
            <span className="text-sm text-gray-400">High</span>
          </div>
          <h3 className="text-3xl font-bold text-white mb-1">{stats?.high_count || 0}</h3>
          <p className="text-gray-400 text-sm">Vulnerabilities</p>
        </div>
      </div>

      {/* Charts and Recent Scans */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Severity Distribution Chart */}
        <div className="lg:col-span-1 glass rounded-xl p-6">
          <h3 className="text-xl font-semibold text-white mb-4">Severity Distribution</h3>
          {chartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <PieChart>
                <Pie
                  data={chartData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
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
            <div className="h-64 flex items-center justify-center text-gray-400">
              No vulnerability data yet
            </div>
          )}
        </div>

        {/* Recent Scans */}
        <div className="lg:col-span-2 glass rounded-xl p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-xl font-semibold text-white">Recent Scans</h3>
            <Link
              to="/new-scan"
              className="px-4 py-2 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-lg hover:from-purple-700 hover:to-pink-700 transition-all text-sm font-medium"
            >
              New Scan
            </Link>
          </div>
          <div className="space-y-3">
            {tasks.length > 0 ? (
              tasks.map((task) => (
                <Link
                  key={task.id}
                  to={`/task/${task.id}`}
                  className="block p-4 bg-gray-800/50 hover:bg-gray-800 rounded-lg transition-all border border-gray-700 hover:border-purple-500"
                >
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <div className="flex items-center space-x-3 mb-2">
                        <span className="text-white font-medium">{task.prefix}</span>
                        <span className={`px-2 py-1 rounded text-xs border ${getStatusBadge(task.status)}`}>
                          {task.status}
                        </span>
                      </div>
                      <div className="flex items-center space-x-4 text-sm text-gray-400">
                        <span className="flex items-center">
                          <Clock className="w-4 h-4 mr-1" />
                          {new Date(task.created_at).toLocaleString()}
                        </span>
                        <span>{task.target_count} target(s)</span>
                      </div>
                    </div>
                    <ArrowRight className="w-5 h-5 text-gray-400" />
                  </div>
                </Link>
              ))
            ) : (
              <div className="text-center py-8 text-gray-400">
                No scans yet. Create your first scan to get started.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
