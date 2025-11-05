import { useEffect, useState } from 'react';
import { FiMapPin, FiCheckCircle, FiBell, FiTrendingUp } from 'react-icons/fi';
import { api } from '../services/api';
import type { DashboardStats, PriceAlert } from '../services/api';
import { format } from 'date-fns';

const Dashboard = () => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [recentAlerts, setRecentAlerts] = useState<PriceAlert[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [statsData, alertsData] = await Promise.all([
        api.getDashboardStats(),
        api.getAlerts(5),
      ]);
      setStats(statsData);
      setRecentAlerts(alertsData);
    } catch (err) {
      setError('Failed to load dashboard data. Please check if the API is running.');
      console.error('Dashboard error:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-800">{error}</p>
        <button
          onClick={fetchData}
          className="mt-2 px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700"
        >
          Retry
        </button>
      </div>
    );
  }

  const statCards = [
    {
      name: 'Total Routes',
      value: stats?.total_routes || 0,
      icon: FiMapPin,
      color: 'bg-blue-500',
    },
    {
      name: 'Active Routes',
      value: stats?.active_routes || 0,
      icon: FiCheckCircle,
      color: 'bg-green-500',
    },
    {
      name: 'Total Alerts',
      value: stats?.total_alerts || 0,
      icon: FiBell,
      color: 'bg-yellow-500',
    },
    {
      name: 'Recent Alerts (24h)',
      value: stats?.recent_alerts || 0,
      icon: FiTrendingUp,
      color: 'bg-purple-500',
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <button
          onClick={fetchData}
          className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
        >
          Refresh
        </button>
      </div>

      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {statCards.map((stat) => (
          <div key={stat.name} className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">{stat.name}</p>
                <p className="mt-2 text-3xl font-semibold text-gray-900">{stat.value}</p>
              </div>
              <div className={`${stat.color} p-3 rounded-lg`}>
                <stat.icon className="h-6 w-6 text-white" />
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b border-gray-200">
          <h2 className="text-xl font-semibold text-gray-900">Recent Alerts</h2>
        </div>
        <div className="p-6">
          {recentAlerts.length === 0 ? (
            <p className="text-gray-500 text-center py-8">No alerts yet</p>
          ) : (
            <div className="space-y-4">
              {recentAlerts.map((alert) => (
                <div
                  key={alert.id}
                  className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center space-x-2">
                        <span
                          className={`px-2 py-1 text-xs font-semibold rounded ${
                            alert.alert_type === 'error_fare'
                              ? 'bg-red-100 text-red-800'
                              : 'bg-yellow-100 text-yellow-800'
                          }`}
                        >
                          {alert.alert_type === 'error_fare' ? 'Error Fare' : 'Price Drop'}
                        </span>
                        {alert.drop_percentage && (
                          <span className="text-sm font-medium text-red-600">
                            -{alert.drop_percentage.toFixed(1)}%
                          </span>
                        )}
                      </div>
                      <p className="mt-2 text-gray-900">{alert.message}</p>
                      <div className="mt-2 flex items-center space-x-4 text-sm text-gray-500">
                        <span>{alert.currency} {alert.new_price.toFixed(2)}</span>
                        {alert.airline && <span>{alert.airline}</span>}
                        <span>{format(new Date(alert.created_at), 'MMM d, yyyy HH:mm')}</span>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
