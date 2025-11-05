import { useEffect, useState } from 'react';
import { FiPlus, FiTrash2, FiRefreshCw, FiMapPin, FiCalendar, FiUsers, FiTrendingDown } from 'react-icons/fi';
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
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    fetchRoutes();
  }, []);

  const fetchRoutes = async (isRefresh = false) => {
    try {
      if (isRefresh) setRefreshing(true);
      else setLoading(true);
      setError(null);
      const data = await api.getRoutes();
      setRoutes(data);
    } catch (err) {
      setError('Failed to load routes. Please check if the API is running.');
      console.error('Routes error:', err);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const handleCreateRoute = async (routeData: RouteCreate) => {
    try {
      await api.createRoute(routeData);
      setModalOpen(false);
      await fetchRoutes(true);
    } catch (err) {
      console.error('Create route error:', err);
      throw err;
    }
  };

  const handleDeleteRoute = async (routeId: number) => {
    if (!window.confirm('Are you sure you want to stop monitoring this route?')) return;

    try {
      setDeleting(routeId);
      await api.deleteRoute(routeId);
      await fetchRoutes(true);
    } catch (err) {
      console.error('Delete route error:', err);
      alert('Failed to delete route');
    } finally {
      setDeleting(null);
    }
  };

  if (loading) {
    return (
      <div className="space-y-6 animate-fade-in">
        <div className="flex items-center justify-between">
          <div className="h-10 bg-gray-200 rounded-lg w-64 animate-pulse"></div>
          <div className="flex space-x-3">
            <div className="h-10 bg-gray-200 rounded-lg w-24 animate-pulse"></div>
            <div className="h-10 bg-gray-200 rounded-lg w-32 animate-pulse"></div>
          </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3].map((i) => (
            <div key={i} className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg p-6 animate-pulse">
              <div className="h-6 bg-gray-200 rounded w-32 mb-4"></div>
              <div className="space-y-3">
                <div className="h-4 bg-gray-200 rounded w-full"></div>
                <div className="h-4 bg-gray-200 rounded w-3/4"></div>
                <div className="h-4 bg-gray-200 rounded w-1/2"></div>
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
          <FiMapPin className="h-8 w-8 text-white" />
        </div>
        <h3 className="text-xl font-bold text-red-800 mb-2">Connection Error</h3>
        <p className="text-red-700 mb-6">{error}</p>
        <button
          onClick={() => fetchRoutes()}
          className="px-6 py-3 bg-gradient-to-r from-red-500 to-red-600 text-white font-semibold rounded-xl hover:from-red-600 hover:to-red-700 transition-all duration-200 shadow-lg hover:shadow-xl transform hover:scale-105"
        >
          Try Again
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-bold bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">
            Monitored Routes
          </h1>
          <p className="text-gray-600 mt-2">Track flight prices for your favorite routes</p>
        </div>
        <div className="flex space-x-3">
          <button
            onClick={() => fetchRoutes(true)}
            disabled={refreshing}
            className="flex items-center px-4 py-3 bg-white/80 backdrop-blur-sm text-gray-700 rounded-xl hover:shadow-lg border border-gray-200 transition-all duration-200 transform hover:scale-105 disabled:opacity-50"
          >
            <FiRefreshCw className={`mr-2 h-5 w-5 ${refreshing ? 'animate-spin' : ''}`} />
            Refresh
          </button>
          <button
            onClick={() => setModalOpen(true)}
            className="flex items-center px-5 py-3 gradient-bg text-white font-semibold rounded-xl hover:shadow-lg hover:shadow-indigo-500/50 transition-all duration-200 transform hover:scale-105"
          >
            <FiPlus className="mr-2 h-5 w-5" />
            Add Route
          </button>
        </div>
      </div>

      {routes.length === 0 ? (
        <div className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-xl p-16 text-center border border-gray-100">
          <div className="w-24 h-24 bg-gradient-to-br from-indigo-100 to-purple-100 rounded-full flex items-center justify-center mx-auto mb-6">
            <FiMapPin className="h-12 w-12 text-indigo-600" />
          </div>
          <h3 className="text-2xl font-bold text-gray-800 mb-2">No Routes Yet</h3>
          <p className="text-gray-600 mb-8 max-w-md mx-auto">
            Start monitoring flight prices by adding your first route. Get notified when prices drop!
          </p>
          <button
            onClick={() => setModalOpen(true)}
            className="inline-flex items-center px-6 py-3 gradient-bg text-white font-semibold rounded-xl hover:shadow-lg hover:shadow-indigo-500/50 transition-all duration-200 transform hover:scale-105"
          >
            <FiPlus className="mr-2 h-5 w-5" />
            Add Your First Route
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {routes.map((route, index) => (
            <div
              key={route.id}
              className="group bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 overflow-hidden border border-gray-100 hover:-translate-y-2 animate-slide-in"
              style={{ animationDelay: `${index * 50}ms` }}
            >
              <div className="p-6">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1">
                    <div className="flex items-center space-x-2 mb-3">
                      <div className="w-10 h-10 gradient-blue rounded-xl flex items-center justify-center shadow-md">
                        <FiMapPin className="h-5 w-5 text-white" />
                      </div>
                      <div>
                        <h3 className="text-xl font-bold text-gray-900">
                          {route.origin} → {route.destination}
                        </h3>
                      </div>
                    </div>
                    <span
                      className={`inline-flex items-center px-3 py-1 text-xs font-bold rounded-full ${
                        route.is_active
                          ? 'bg-gradient-to-r from-green-400 to-emerald-500 text-white shadow-md'
                          : 'bg-gray-200 text-gray-600'
                      }`}
                    >
                      <div className={`w-1.5 h-1.5 rounded-full mr-2 ${route.is_active ? 'bg-white animate-pulse' : 'bg-gray-500'}`}></div>
                      {route.is_active ? 'Monitoring' : 'Inactive'}
                    </span>
                  </div>
                  <button
                    onClick={() => handleDeleteRoute(route.id)}
                    disabled={deleting === route.id}
                    className="p-2.5 text-red-600 hover:bg-red-50 rounded-xl transition-all duration-200 disabled:opacity-50 hover:scale-110"
                    title="Delete route"
                  >
                    {deleting === route.id ? (
                      <FiRefreshCw className="h-5 w-5 animate-spin" />
                    ) : (
                      <FiTrash2 className="h-5 w-5" />
                    )}
                  </button>
                </div>

                <div className="space-y-3 mt-6">
                  <div className="flex items-center text-sm text-gray-700 bg-gray-50 rounded-lg p-3">
                    <FiCalendar className="h-4 w-4 text-indigo-600 mr-3" />
                    <div>
                      <span className="font-semibold">Departure:</span>{' '}
                      <span className="text-gray-900">{format(new Date(route.departure_date), 'MMM d, yyyy')}</span>
                    </div>
                  </div>
                  
                  {route.return_date && (
                    <div className="flex items-center text-sm text-gray-700 bg-gray-50 rounded-lg p-3">
                      <FiCalendar className="h-4 w-4 text-purple-600 mr-3" />
                      <div>
                        <span className="font-semibold">Return:</span>{' '}
                        <span className="text-gray-900">{format(new Date(route.return_date), 'MMM d, yyyy')}</span>
                      </div>
                    </div>
                  )}
                  
                  <div className="flex items-center text-sm text-gray-700 bg-gray-50 rounded-lg p-3">
                    <FiUsers className="h-4 w-4 text-blue-600 mr-3" />
                    <div>
                      <span className="font-semibold">Passengers:</span>{' '}
                      <span className="text-gray-900">{(route.adults || 1) + (route.children || 0) + (route.infants || 0)}</span>
                      <span className="text-gray-500 ml-2">
                        ({route.adults || 1} adult{(route.adults || 1) > 1 ? 's' : ''}{route.children ? `, ${route.children} child` : ''}{route.infants ? `, ${route.infants} infant` : ''})
                      </span>
                    </div>
                  </div>
                  
                  {route.cabin_class && (
                    <div className="flex items-center text-sm text-gray-700 bg-gray-50 rounded-lg p-3">
                      <div className="w-4 h-4 bg-green-600 rounded-full mr-3 flex items-center justify-center">
                        <span className="text-white text-xs">✓</span>
                      </div>
                      <div>
                        <span className="font-semibold">Class:</span>{' '}
                        <span className="text-gray-900 capitalize">{route.cabin_class}</span>
                      </div>
                    </div>
                  )}
                  
                  {route.drop_threshold && (
                    <div className="flex items-center text-sm text-gray-700 bg-gradient-to-r from-yellow-50 to-orange-50 rounded-lg p-3 border border-orange-200">
                      <FiTrendingDown className="h-4 w-4 text-orange-600 mr-3" />
                      <div>
                        <span className="font-semibold text-orange-700">Alert at:</span>{' '}
                        <span className="text-orange-900 font-bold">{route.drop_threshold}% drop</span>
                      </div>
                    </div>
                  )}
                </div>
              </div>
              
              <div className="h-1 gradient-bg transform scale-x-0 group-hover:scale-x-100 transition-transform duration-300"></div>
            </div>
          ))}
        </div>
      )}

      {modalOpen && (
        <RouteModal
          isOpen={modalOpen}
          onClose={() => setModalOpen(false)}
          onSubmit={handleCreateRoute}
        />
      )}
    </div>
  );
};

export default Routes;
