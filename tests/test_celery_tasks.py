import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
from app.workers.tasks import monitor_route, monitor_all_routes
from app.models.models import MonitoredRoute, PriceHistory


class TestCeleryTasks:
    @patch('app.workers.tasks.SessionLocal')
    def test_monitor_all_routes_task(self, mock_session):
        mock_db = MagicMock()
        mock_session.return_value = mock_db
        
        mock_routes = [
            Mock(id=1, is_active=True),
            Mock(id=2, is_active=True),
        ]
        mock_db.query.return_value.filter.return_value.all.return_value = mock_routes
        
        with patch('app.workers.tasks.monitor_route.delay') as mock_delay:
            result = monitor_all_routes()
            
            assert mock_delay.call_count == 2
            assert result["monitored_routes"] == 2
    
    def test_database_task_cleanup(self):
        from app.workers.tasks import DatabaseTask
        
        task = DatabaseTask()
        task._db = MagicMock()
        
        task.after_return()
        
        task._db.close.assert_called_once()
