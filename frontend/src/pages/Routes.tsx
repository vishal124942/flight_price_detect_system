import { useEffect, useState } from 'react';
import { FiPlus, FiTrash2, FiRefreshCw } from 'react-icons/fi';
import { api } from '../services/api';
import type { MonitoredRoute, RouteCreate } from '../services/api';
import { format } from 'date-fns';
import RouteModal from '../components/RouteModal';

const Routes = () => {
  const [routes, setRoutes] = useState<MonitoredRoute[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [deleting, setDeleting] = useState<number | null>(null);

  useEffect(() => {
    fetchRoutes();
  }, []);

  const fetchRoutes = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await api.getRoutes();
      setRoutes(data);
    } catch (err) {
      setError('Failed to load routes. Please check if the API is running.');
      console.error('Routes error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateRoute = async (routeData: RouteCreate) => {
    try {
      await api.createRoute(routeData);
      setModalOpen(false);
      await fetchRoutes();
    } catch (err) {
      console.error('Create route error:', err);
      throw err;
    }
  };

  const handleDeleteRoute = async (routeId: number) => {
    if (!window.confirm('Are you sure you want to delete this route?')) return;

    try {
      setDeleting(routeId);
      await api.deleteRoute(routeId);
      await fetchRoutes();
    } catch (err) {
      console.error('Delete route error:', err);
      alert('Failed to delete route');
    } finally {
      setDeleting(null);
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
          onClick={fetchRoutes}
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
        <h1 className="text-3xl font-bold text-gray-900">Monitored Routes</h1>
        <div className="flex space-x-3">
          <button
            onClick={fetchRoutes}
            className="flex items-center px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors"
          >
            <FiRefreshCw className="mr-2 h-5 w-5" />
            Refresh
          </button>
          <button
            onClick={() => setModalOpen(true)}
            className="flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
          >
            <FiPlus className="mr-2 h-5 w-5" />
            Add Route
          </button>
        </div>
      </div>

      {routes.length === 0 ? (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <p className="text-gray-500 mb-4">No monitored routes yet</p>
          <button
            onClick={() => setModalOpen(true)}
            className="inline-flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700"
          >
            <FiPlus className="mr-2 h-5 w-5" />
            Add Your First Route
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {routes.map((route) => (
            <div
              key={route.id}
              className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow p-6"
            >
              <div className="flex items-start justify-between mb-4">
                <div className="flex-1">
                  <h3 className="text-lg font-semibold text-gray-900">
                    {route.origin} → {route.destination}
                  </h3>
                  <span
                    className={`inline-block mt-2 px-2 py-1 text-xs font-semibold rounded ${
                      route.is_active
                        ? 'bg-green-100 text-green-800'
                        : 'bg-gray-100 text-gray-800'
                    }`}
                  >
                    {route.is_active ? 'Active' : 'Inactive'}
                  </span>
                </div>
                <button
                  onClick={() => handleDeleteRoute(route.id)}
                  disabled={deleting === route.id}
                  className="p-2 text-red-600 hover:bg-red-50 rounded-md transition-colors disabled:opacity-50"
                >
                  {deleting === route.id ? (
                    <FiRefreshCw className="h-5 w-5 animate-spin" />
                  ) : (
                    <FiTrash2 className="h-5 w-5" />
                  )}
                </button>
              </div>

              <div className="space-y-2 text-sm text-gray-600">
                <div>
                  <span className="font-medium">Departure:</span>{' '}
                  {format(new Date(route.departure_date), 'MMM d, yyyy')}
                </div>
                {route.return_date && (
                  <div>
                    <span className="font-medium">Return:</span>{' '}
                    {format(new Date(route.return_date), 'MMM d, yyyy')}
                  </div>
                )}
                <div>
                  <span className="font-medium">Passengers:</span>{' '}
                  {(route.adults || 1) + (route.children || 0) + (route.infants || 0)}
                </div>
                {route.cabin_class && (
                  <div>
                    <span className="font-medium">Class:</span> {route.cabin_class}
                  </div>
                )}
                {route.drop_threshold && (
                  <div>
                    <span className="font-medium">Alert Threshold:</span>{' '}
                    {route.drop_threshold}%
                  </div>
                )}
              </div>

              <div className="mt-4 pt-4 border-t border-gray-200">
                <p className="text-xs text-gray-500">
                  Created {format(new Date(route.created_at), 'MMM d, yyyy')}
                </p>
              </div>
            </div>
          ))}
        </div>
      )}

      <RouteModal
        isOpen={modalOpen}
        onClose={() => setModalOpen(false)}
        onSubmit={handleCreateRoute}
      />
    </div>
  );
};

export default Routes;
