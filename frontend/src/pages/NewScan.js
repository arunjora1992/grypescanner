import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../utils/api';
import toast from 'react-hot-toast';
import { Server, Plus, Trash2 } from 'lucide-react';

function NewScan() {
  const [prefix, setPrefix] = useState(`scan_${Date.now()}`);
  const [targets, setTargets] = useState([{ host: '', username: '', password: '', sudo_password: '' }]);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const addTarget = () => {
    setTargets([...targets, { host: '', username: '', password: '', sudo_password: '' }]);
  };

  const removeTarget = (index) => {
    setTargets(targets.filter((_, i) => i !== index));
  };

  const updateTarget = (index, field, value) => {
    const updated = [...targets];
    updated[index][field] = value;
    setTargets(updated);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validate targets
    const validTargets = targets.filter(t => t.host && t.username && t.password);
    if (validTargets.length === 0) {
      toast.error('Please add at least one valid target');
      return;
    }

    setLoading(true);
    try {
      const response = await api.post('/tasks', {
        prefix,
        targets: validTargets.map(t => ({
          ...t,
          sudo_password: t.sudo_password || t.password
        }))
      });
      toast.success('Scan created successfully!');
      navigate(`/task/${response.data.id}`);
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to create scan');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto animate-fade-in">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">New Vulnerability Scan</h1>
        <p className="text-gray-400">Configure and launch a new Grype vulnerability scan</p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Scan Prefix */}
        <div className="glass rounded-xl p-6">
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Scan Prefix
          </label>
          <input
            type="text"
            value={prefix}
            onChange={(e) => setPrefix(e.target.value)}
            className="w-full px-4 py-3 bg-gray-800/50 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
            placeholder="e.g., prod_scan_2024"
            required
          />
        </div>

        {/* Targets */}
        <div className="glass rounded-xl p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-white">Target Hosts</h3>
            <button
              type="button"
              onClick={addTarget}
              className="flex items-center space-x-2 px-4 py-2 bg-purple-600 hover:bg-purple-700 text-white rounded-lg transition-all"
            >
              <Plus className="w-4 h-4" />
              <span>Add Target</span>
            </button>
          </div>

          <div className="space-y-4">
            {targets.map((target, index) => (
              <div key={index} className="p-4 bg-gray-800/50 rounded-lg border border-gray-700">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center space-x-2">
                    <Server className="w-5 h-5 text-purple-400" />
                    <span className="text-white font-medium">Target {index + 1}</span>
                  </div>
                  {targets.length > 1 && (
                    <button
                      type="button"
                      onClick={() => removeTarget(index)}
                      className="p-2 text-red-400 hover:bg-red-900/20 rounded-lg transition-all"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  )}
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-400 mb-2">
                      Host / IP Address
                    </label>
                    <input
                      type="text"
                      value={target.host}
                      onChange={(e) => updateTarget(index, 'host', e.target.value)}
                      className="w-full px-4 py-2 bg-gray-900/50 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
                      placeholder="192.168.1.100"
                      required
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-400 mb-2">
                      SSH Username
                    </label>
                    <input
                      type="text"
                      value={target.username}
                      onChange={(e) => updateTarget(index, 'username', e.target.value)}
                      className="w-full px-4 py-2 bg-gray-900/50 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
                      placeholder="root"
                      required
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-400 mb-2">
                      SSH Password
                    </label>
                    <input
                      type="password"
                      value={target.password}
                      onChange={(e) => updateTarget(index, 'password', e.target.value)}
                      className="w-full px-4 py-2 bg-gray-900/50 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
                      placeholder="••••••••"
                      required
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-400 mb-2">
                      Sudo Password (optional)
                    </label>
                    <input
                      type="password"
                      value={target.sudo_password}
                      onChange={(e) => updateTarget(index, 'sudo_password', e.target.value)}
                      className="w-full px-4 py-2 bg-gray-900/50 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
                      placeholder="Leave empty to use SSH password"
                    />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Submit */}
        <div className="flex items-center justify-end space-x-4">
          <button
            type="button"
            onClick={() => navigate('/')}
            className="px-6 py-3 bg-gray-800 hover:bg-gray-700 text-white rounded-lg transition-all"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={loading}
            className="px-6 py-3 bg-gradient-to-r from-purple-600 to-pink-600 text-white font-semibold rounded-lg hover:from-purple-700 hover:to-pink-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg"
          >
            {loading ? 'Creating...' : 'Start Scan'}
          </button>
        </div>
      </form>
    </div>
  );
}

export default NewScan;
