import { useEffect, useState } from 'react';
import { FiRefreshCw, FiExternalLink } from 'react-icons/fi';
import { api } from '../services/api';
import type { PriceAlert } from '../services/api';
import { format } from 'date-fns';

const Alerts = () => {
  const [alerts, setAlerts] = useState<PriceAlert[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<'all' | 'price_drop' | 'error_fare'>('all');

  useEffect(() => {
    fetchAlerts();
  }, []);

  const fetchAlerts = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await api.getAlerts(100);
      setAlerts(data);
    } catch (err) {
      setError('Failed to load alerts. Please check if the API is running.');
      console.error('Alerts error:', err);
    } finally {
      setLoading(false);
    }
  };

  const filteredAlerts = alerts.filter((alert) => {
    if (filter === 'all') return true;
    return alert.alert_type === filter;
  });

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
          onClick={fetchAlerts}
          className="mt-2 px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700"
        >
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Price Alerts</h1>
        <button
          onClick={fetchAlerts}
          className="flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
        >
          <FiRefreshCw className="mr-2 h-5 w-5" />
          Refresh
        </button>
      </div>

      <div className="bg-white rounded-lg shadow p-4">
        <div className="flex space-x-2">
          <button
            onClick={() => setFilter('all')}
            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              filter === 'all'
                ? 'bg-primary-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            All ({alerts.length})
          </button>
          <button
            onClick={() => setFilter('price_drop')}
            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              filter === 'price_drop'
                ? 'bg-primary-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            Price Drops ({alerts.filter((a) => a.alert_type === 'price_drop').length})
          </button>
          <button
            onClick={() => setFilter('error_fare')}
            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              filter === 'error_fare'
                ? 'bg-primary-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            Error Fares ({alerts.filter((a) => a.alert_type === 'error_fare').length})
          </button>
        </div>
      </div>

      {filteredAlerts.length === 0 ? (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <p className="text-gray-500">No alerts found</p>
        </div>
      ) : (
        <div className="space-y-4">
          {filteredAlerts.map((alert) => (
            <div
              key={alert.id}
              className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow p-6"
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-3 mb-3">
                    <span
                      className={`px-3 py-1 text-sm font-semibold rounded ${
                        alert.alert_type === 'error_fare'
                          ? 'bg-red-100 text-red-800'
                          : 'bg-yellow-100 text-yellow-800'
                      }`}
                    >
                      {alert.alert_type === 'error_fare' ? 'Error Fare' : 'Price Drop'}
                    </span>
                    {alert.drop_percentage && (
                      <span className="text-lg font-bold text-red-600">
                        -{alert.drop_percentage.toFixed(1)}%
                      </span>
                    )}
                    {!alert.is_sent && (
                      <span className="px-2 py-1 text-xs font-semibold bg-gray-100 text-gray-600 rounded">
                        Pending
                      </span>
                    )}
                  </div>

                  <p className="text-lg text-gray-900 mb-4">{alert.message}</p>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                    <div>
                      <span className="font-medium text-gray-600">Current Price:</span>
                      <span className="ml-2 text-lg font-bold text-green-600">
                        {alert.currency} {alert.new_price.toFixed(2)}
                      </span>
                    </div>
                    {alert.old_price && (
                      <div>
                        <span className="font-medium text-gray-600">Previous Price:</span>
                        <span className="ml-2 text-gray-500 line-through">
                          {alert.currency} {alert.old_price.toFixed(2)}
                        </span>
                      </div>
                    )}
                    {alert.airline && (
                      <div>
                        <span className="font-medium text-gray-600">Airline:</span>
                        <span className="ml-2 text-gray-900">{alert.airline}</span>
                      </div>
                    )}
                    <div>
                      <span className="font-medium text-gray-600">Detected:</span>
                      <span className="ml-2 text-gray-900">
                        {format(new Date(alert.created_at), 'MMM d, yyyy HH:mm')}
                      </span>
                    </div>
                  </div>

                  {alert.channels_sent && alert.channels_sent.length > 0 && (
                    <div className="mt-4 flex items-center space-x-2">
                      <span className="text-sm font-medium text-gray-600">Sent via:</span>
                      {alert.channels_sent.map((channel) => (
                        <span
                          key={channel}
                          className="px-2 py-1 text-xs font-semibold bg-blue-100 text-blue-800 rounded"
                        >
                          {channel}
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                {alert.booking_url && (
                  <a
                    href={alert.booking_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="ml-4 flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
                  >
                    Book Now
                    <FiExternalLink className="ml-2 h-4 w-4" />
                  </a>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default Alerts;
