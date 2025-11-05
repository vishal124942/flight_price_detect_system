import { useEffect, useState } from 'react';
import { FiBell, FiFilter, FiRefreshCw, FiTrendingDown, FiZap, FiExternalLink } from 'react-icons/fi';
import { api } from '../services/api';
import type { PriceAlert } from '../services/api';
import { format } from 'date-fns';

const Alerts = () => {
  const [alerts, setAlerts] = useState<PriceAlert[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<'all' | 'price_drop' | 'error_fare'>('all');
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    fetchAlerts();
  }, []);

  const fetchAlerts = async (isRefresh = false) => {
    try {
      if (isRefresh) setRefreshing(true);
      else setLoading(true);
      setError(null);
      const data = await api.getAlerts(100);
      setAlerts(data);
    } catch (err) {
      setError('Failed to load alerts. Please check if the API is running.');
      console.error('Alerts error:', err);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const filteredAlerts = alerts.filter((alert) => {
    if (filter === 'all') return true;
    return alert.alert_type === filter;
  });

  if (loading) {
    return (
      <div className="space-y-6 animate-fade-in">
        <div className="flex items-center justify-between">
          <div className="h-10 bg-gray-200 rounded-lg w-48 animate-pulse"></div>
          <div className="flex space-x-3">
            <div className="h-10 bg-gray-200 rounded-lg w-32 animate-pulse"></div>
            <div className="h-10 bg-gray-200 rounded-lg w-24 animate-pulse"></div>
          </div>
        </div>
        <div className="space-y-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg p-6 animate-pulse">
              <div className="h-6 bg-gray-200 rounded w-48 mb-4"></div>
              <div className="space-y-2">
                <div className="h-4 bg-gray-200 rounded w-full"></div>
                <div className="h-4 bg-gray-200 rounded w-3/4"></div>
              </div>
            </div>
          ))}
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
          onClick={() => fetchAlerts()}
          className="px-6 py-3 bg-gradient-to-r from-red-500 to-red-600 text-white font-semibold rounded-xl hover:from-red-600 hover:to-red-700 transition-all duration-200 shadow-lg hover:shadow-xl transform hover:scale-105"
        >
          Try Again
        </button>
      </div>
    );
  }

  const stats = {
    total: alerts.length,
    priceDrops: alerts.filter(a => a.alert_type === 'price_drop').length,
    errorFares: alerts.filter(a => a.alert_type === 'error_fare').length,
  };

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-bold bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">
            Price Alerts
          </h1>
          <p className="text-gray-600 mt-2">Track all detected price drops and error fares</p>
        </div>
        <button
          onClick={() => fetchAlerts(true)}
          disabled={refreshing}
          className="flex items-center px-5 py-3 gradient-bg text-white font-semibold rounded-xl hover:shadow-lg hover:shadow-indigo-500/50 transition-all duration-200 transform hover:scale-105 disabled:opacity-50"
        >
          <FiRefreshCw className={`mr-2 h-5 w-5 ${refreshing ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-white/80 backdrop-blur-sm rounded-xl p-6 border-2 border-gray-200 hover:border-indigo-300 transition-colors">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600 mb-1">Total Alerts</p>
              <p className="text-3xl font-bold text-gray-900">{stats.total}</p>
            </div>
            <div className="w-12 h-12 gradient-bg rounded-xl flex items-center justify-center shadow-lg">
              <FiBell className="h-6 w-6 text-white" />
            </div>
          </div>
        </div>

        <div className="bg-white/80 backdrop-blur-sm rounded-xl p-6 border-2 border-gray-200 hover:border-blue-300 transition-colors">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600 mb-1">Price Drops</p>
              <p className="text-3xl font-bold text-blue-600">{stats.priceDrops}</p>
            </div>
            <div className="w-12 h-12 gradient-blue rounded-xl flex items-center justify-center shadow-lg">
              <FiTrendingDown className="h-6 w-6 text-white" />
            </div>
          </div>
        </div>

        <div className="bg-white/80 backdrop-blur-sm rounded-xl p-6 border-2 border-gray-200 hover:border-orange-300 transition-colors">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600 mb-1">Error Fares</p>
              <p className="text-3xl font-bold text-orange-600">{stats.errorFares}</p>
            </div>
            <div className="w-12 h-12 gradient-yellow rounded-xl flex items-center justify-center shadow-lg">
              <FiZap className="h-6 w-6 text-white" />
            </div>
          </div>
        </div>
      </div>

      <div className="flex items-center space-x-3 bg-white/80 backdrop-blur-sm rounded-xl p-4 border border-gray-200">
        <FiFilter className="h-5 w-5 text-gray-500" />
        <span className="text-sm font-semibold text-gray-700">Filter:</span>
        <div className="flex space-x-2">
          {[
            { value: 'all', label: 'All Alerts', icon: FiBell },
            { value: 'price_drop', label: 'Price Drops', icon: FiTrendingDown },
            { value: 'error_fare', label: 'Error Fares', icon: FiZap },
          ].map((option) => (
            <button
              key={option.value}
              onClick={() => setFilter(option.value as typeof filter)}
              className={`flex items-center px-4 py-2 rounded-lg text-sm font-semibold transition-all duration-200 ${
                filter === option.value
                  ? 'gradient-bg text-white shadow-lg shadow-indigo-500/50 scale-105'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              <option.icon className="h-4 w-4 mr-2" />
              {option.label}
            </button>
          ))}
        </div>
      </div>

      {filteredAlerts.length === 0 ? (
        <div className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-xl p-16 text-center border border-gray-100">
          <div className="w-24 h-24 bg-gradient-to-br from-indigo-100 to-purple-100 rounded-full flex items-center justify-center mx-auto mb-6">
            <FiBell className="h-12 w-12 text-indigo-600" />
          </div>
          <h3 className="text-2xl font-bold text-gray-800 mb-2">No Alerts Yet</h3>
          <p className="text-gray-600 max-w-md mx-auto">
            {filter === 'all' 
              ? 'Your price alerts will appear here once the system detects price drops or error fares.'
              : `No ${filter === 'price_drop' ? 'price drop' : 'error fare'} alerts found.`
            }
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {filteredAlerts.map((alert, index) => (
            <div
              key={alert.id}
              className="group bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 overflow-hidden border border-gray-100 animate-slide-in"
              style={{ animationDelay: `${index * 30}ms` }}
            >
              <div className="p-6">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center space-x-3">
                    <div className={`p-3 rounded-xl shadow-lg ${
                      alert.alert_type === 'error_fare' 
                        ? 'gradient-yellow' 
                        : 'gradient-blue'
                    }`}>
                      {alert.alert_type === 'error_fare' ? (
                        <FiZap className="h-6 w-6 text-white" />
                      ) : (
                        <FiTrendingDown className="h-6 w-6 text-white" />
                      )}
                    </div>
                    <div>
                      <span className={`inline-flex items-center px-4 py-1.5 rounded-full text-sm font-bold shadow-md ${
                        alert.alert_type === 'error_fare'
                          ? 'bg-gradient-to-r from-yellow-400 to-orange-500 text-white'
                          : 'bg-gradient-to-r from-blue-400 to-indigo-500 text-white'
                      }`}>
                        {alert.alert_type === 'error_fare' ? '🔥 Error Fare Alert' : '📉 Price Drop Alert'}
                      </span>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="text-xs text-gray-500 font-medium">
                      {format(new Date(alert.created_at), 'MMM dd, yyyy')}
                    </p>
                    <p className="text-xs text-gray-400">
                      {format(new Date(alert.created_at), 'h:mm a')}
                    </p>
                  </div>
                </div>

                <p className="text-gray-800 font-medium text-lg mb-4">{alert.message}</p>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                  <div className="bg-gradient-to-br from-gray-50 to-gray-100 rounded-xl p-4 border border-gray-200">
                    <div className="flex items-center justify-between">
                      <div>
                        {alert.old_price && (
                          <>
                            <p className="text-xs text-gray-500 mb-1">Previous Price</p>
                            <p className="text-xl font-bold text-gray-400 line-through">
                              {alert.currency} {alert.old_price.toFixed(2)}
                            </p>
                          </>
                        )}
                      </div>
                      <div className="text-right">
                        <p className="text-xs text-gray-500 mb-1">New Price</p>
                        <p className="text-2xl font-bold text-green-600">
                          {alert.currency} {alert.new_price.toFixed(2)}
                        </p>
                      </div>
                    </div>
                  </div>

                  <div className="bg-gradient-to-br from-green-50 to-emerald-50 rounded-xl p-4 border border-green-200">
                    <div className="flex items-center justify-between h-full">
                      {alert.drop_percentage ? (
                        <div className="flex items-center space-x-3">
                          <div className="w-12 h-12 bg-green-500 rounded-full flex items-center justify-center shadow-lg">
                            <FiTrendingDown className="h-6 w-6 text-white" />
                          </div>
                          <div>
                            <p className="text-xs text-green-700 font-medium mb-1">Price Reduction</p>
                            <p className="text-3xl font-bold text-green-600">
                              {alert.drop_percentage.toFixed(0)}%
                            </p>
                          </div>
                        </div>
                      ) : (
                        <div className="flex items-center space-x-3">
                          <div className="w-12 h-12 gradient-green rounded-full flex items-center justify-center shadow-lg">
                            <FiZap className="h-6 w-6 text-white" />
                          </div>
                          <div>
                            <p className="text-sm font-semibold text-green-700">Amazing Deal!</p>
                            <p className="text-xs text-green-600">Potential error fare</p>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </div>

                <div className="flex items-center justify-between flex-wrap gap-3">
                  <div className="flex items-center space-x-4 text-sm text-gray-600">
                    {alert.airline && (
                      <div className="flex items-center space-x-2 bg-gray-50 px-3 py-2 rounded-lg">
                        <span className="font-semibold">Airline:</span>
                        <span className="text-gray-900">{alert.airline}</span>
                      </div>
                    )}
                    {alert.is_sent && (
                      <div className="flex items-center space-x-2 bg-green-50 px-3 py-2 rounded-lg">
                        <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                        <span className="text-green-700 font-medium">Notification Sent</span>
                      </div>
                    )}
                  </div>

                  {alert.booking_url && (
                    <a
                      href={alert.booking_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center space-x-2 px-6 py-3 gradient-bg text-white font-semibold rounded-xl hover:shadow-lg hover:shadow-indigo-500/50 transition-all duration-200 transform hover:scale-105"
                    >
                      <span>Book This Flight</span>
                      <FiExternalLink className="h-4 w-4" />
                    </a>
                  )}
                </div>
              </div>

              <div className={`h-1 ${
                alert.alert_type === 'error_fare' ? 'gradient-yellow' : 'gradient-blue'
              } transform scale-x-0 group-hover:scale-x-100 transition-transform duration-300`}></div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default Alerts;
