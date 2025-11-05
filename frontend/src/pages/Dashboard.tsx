import { useEffect, useState } from 'react';
import { FiMapPin, FiCheckCircle, FiBell, FiTrendingUp, FiRefreshCw } from 'react-icons/fi';
import { api } from '../services/api';
import type { DashboardStats, PriceAlert } from '../services/api';
import { format } from 'date-fns';

const Dashboard = () => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [recentAlerts, setRecentAlerts] = useState<PriceAlert[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async (isRefresh = false) => {
    try {
      if (isRefresh) setRefreshing(true);
      else setLoading(true);
      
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
      setRefreshing(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-6 animate-fade-in">
        <div className="flex items-center justify-between">
          <div className="h-10 bg-gray-200 rounded-lg w-48 animate-pulse"></div>
          <div className="h-10 bg-gray-200 rounded-lg w-24 animate-pulse"></div>
        </div>
        
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg p-6 animate-pulse">
              <div className="h-4 bg-gray-200 rounded w-24 mb-4"></div>
              <div className="h-8 bg-gray-200 rounded w-16"></div>
            </div>
          ))}
        </div>
        
        <div className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg p-6">
          <div className="h-6 bg-gray-200 rounded w-32 mb-4"></div>
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-24 bg-gray-200 rounded-xl animate-pulse"></div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-gradient-to-br from-red-50 to-red-100 border-2 border-red-300 rounded-2xl p-8 text-center animate-fade-in shadow-xl">
        <div className="w-16 h-16 bg-red-500 rounded-full flex items-center justify-center mx-auto mb-4">
          <FiBell className="h-8 w-8 text-white" />
        </div>
        <h3 className="text-xl font-bold text-red-800 mb-2">Connection Error</h3>
        <p className="text-red-700 mb-6">{error}</p>
        <button
          onClick={() => fetchData()}
          className="px-6 py-3 bg-gradient-to-r from-red-500 to-red-600 text-white font-semibold rounded-xl hover:from-red-600 hover:to-red-700 transition-all duration-200 shadow-lg hover:shadow-xl transform hover:scale-105"
        >
          Try Again
        </button>
      </div>
    );
  }

  const statCards = [
    {
      name: 'Total Routes',
      value: stats?.total_routes || 0,
      icon: FiMapPin,
      gradient: 'gradient-blue',
      textColor: 'text-blue-600',
      bgColor: 'bg-blue-50',
    },
    {
      name: 'Active Routes',
      value: stats?.active_routes || 0,
      icon: FiCheckCircle,
      gradient: 'gradient-green',
      textColor: 'text-green-600',
      bgColor: 'bg-green-50',
    },
    {
      name: 'Total Alerts',
      value: stats?.total_alerts || 0,
      icon: FiBell,
      gradient: 'gradient-yellow',
      textColor: 'text-orange-600',
      bgColor: 'bg-orange-50',
    },
    {
      name: 'Recent (24h)',
      value: stats?.recent_alerts || 0,
      icon: FiTrendingUp,
      gradient: 'gradient-purple',
      textColor: 'text-purple-600',
      bgColor: 'bg-purple-50',
    },
  ];

  return (
    <div className="space-y-8 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-bold bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">
            Dashboard
          </h1>
          <p className="text-gray-600 mt-2">Monitor your flight price tracking in real-time</p>
        </div>
        <button
          onClick={() => fetchData(true)}
          disabled={refreshing}
          className="flex items-center space-x-2 px-5 py-3 gradient-bg text-white font-semibold rounded-xl hover:shadow-lg hover:shadow-indigo-500/50 transition-all duration-200 transform hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <FiRefreshCw className={`h-5 w-5 ${refreshing ? 'animate-spin' : ''}`} />
          <span>Refresh</span>
        </button>
      </div>

      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {statCards.map((stat, index) => (
          <div
            key={stat.name}
            className="group bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 overflow-hidden border border-gray-100 hover:-translate-y-2 animate-slide-in"
            style={{ animationDelay: `${index * 100}ms` }}
          >
            <div className="p-6">
              <div className="flex items-start justify-between mb-4">
                <div className={`${stat.bgColor} p-3 rounded-xl`}>
                  <stat.icon className={`h-6 w-6 ${stat.textColor}`} />
                </div>
                <div className={`w-12 h-12 ${stat.gradient} rounded-full opacity-20 group-hover:opacity-30 transition-opacity`}></div>
              </div>
              <p className="text-sm font-medium text-gray-600 mb-1">{stat.name}</p>
              <p className={`text-4xl font-bold ${stat.textColor}`}>{stat.value}</p>
            </div>
            <div className={`h-1 ${stat.gradient} transform scale-x-0 group-hover:scale-x-100 transition-transform duration-300`}></div>
          </div>
        ))}
      </div>

      <div className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-xl border border-gray-100 overflow-hidden">
        <div className="px-8 py-6 border-b border-gray-100 bg-gradient-to-r from-indigo-50 to-purple-50">
          <h2 className="text-2xl font-bold text-gray-900">Recent Alerts</h2>
          <p className="text-sm text-gray-600 mt-1">Latest price drops and error fares detected</p>
        </div>
        <div className="p-6">
          {recentAlerts.length === 0 ? (
            <div className="text-center py-16">
              <div className="w-20 h-20 bg-gradient-to-br from-gray-100 to-gray-200 rounded-full flex items-center justify-center mx-auto mb-4">
                <FiBell className="h-10 w-10 text-gray-400" />
              </div>
              <h3 className="text-lg font-semibold text-gray-700 mb-2">No Alerts Yet</h3>
              <p className="text-gray-500 text-sm">Start monitoring routes to receive price alerts</p>
            </div>
          ) : (
            <div className="space-y-4">
              {recentAlerts.map((alert, index) => (
                <div
                  key={alert.id}
                  className="group border-2 border-gray-100 rounded-xl p-5 hover:shadow-lg transition-all duration-200 hover:border-indigo-200 bg-gradient-to-r from-white to-gray-50 animate-slide-in"
                  style={{ animationDelay: `${index * 50}ms` }}
                >
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center space-x-3">
                      <div className={`p-2 rounded-lg ${
                        alert.alert_type === 'error_fare' 
                          ? 'bg-gradient-to-br from-yellow-400 to-orange-500' 
                          : 'bg-gradient-to-br from-blue-400 to-indigo-500'
                      } shadow-lg`}>
                        <FiTrendingUp className="h-5 w-5 text-white" />
                      </div>
                      <div>
                        <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold ${
                          alert.alert_type === 'error_fare'
                            ? 'bg-gradient-to-r from-yellow-100 to-orange-100 text-orange-700'
                            : 'bg-gradient-to-r from-blue-100 to-indigo-100 text-indigo-700'
                        }`}>
                          {alert.alert_type === 'error_fare' ? '🔥 Error Fare' : '📉 Price Drop'}
                        </span>
                      </div>
                    </div>
                    <span className="text-xs text-gray-500 font-medium">
                      {format(new Date(alert.created_at), 'MMM dd, h:mm a')}
                    </span>
                  </div>
                  
                  <p className="text-gray-700 font-medium mb-3">{alert.message}</p>
                  
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-4">
                      {alert.old_price && (
                        <div className="flex items-center space-x-2">
                          <span className="text-xs text-gray-500">Was:</span>
                          <span className="text-sm line-through text-gray-400">{alert.currency} {alert.old_price.toFixed(2)}</span>
                        </div>
                      )}
                      <div className="flex items-center space-x-2">
                        <span className="text-xs text-gray-500">Now:</span>
                        <span className="text-lg font-bold text-green-600">{alert.currency} {alert.new_price.toFixed(2)}</span>
                      </div>
                      {alert.drop_percentage && (
                        <span className="px-3 py-1 bg-green-100 text-green-700 rounded-full text-xs font-bold">
                          -{alert.drop_percentage.toFixed(0)}%
                        </span>
                      )}
                    </div>
                    {alert.booking_url && (
                      <a
                        href={alert.booking_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="px-4 py-2 gradient-bg text-white text-sm font-semibold rounded-lg hover:shadow-lg hover:shadow-indigo-500/50 transition-all duration-200 transform hover:scale-105"
                      >
                        Book Now →
                      </a>
                    )}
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
