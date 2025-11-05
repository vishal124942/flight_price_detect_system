import pytest
from datetime import datetime, timedelta
from app.services.flight_apis import FlightAPIBase, FlightAPIAggregator, KiwiAPI, AmadeusAPI, DuffelAPI


class TestFlightAPIBase:
    def test_base_class_search_not_implemented(self):
        api = FlightAPIBase()
        
        with pytest.raises(NotImplementedError):
            import asyncio
            asyncio.run(api.search_flights(
                origin="NYC",
                destination="LON",
                departure_date=datetime.utcnow() + timedelta(days=30)
            ))


class TestKiwiAPI:
    def test_kiwi_api_initialization(self):
        api = KiwiAPI()
        assert api.BASE_URL == "https://api.tequila.kiwi.com"
        assert hasattr(api, 'api_key')


class TestAmadeusAPI:
    def test_amadeus_api_initialization(self):
        api = AmadeusAPI()
        assert api.BASE_URL == "https://api.amadeus.com"
        assert hasattr(api, 'api_key')
        assert hasattr(api, 'api_secret')


class TestDuffelAPI:
    def test_duffel_api_initialization(self):
        api = DuffelAPI()
        assert api.BASE_URL == "https://api.duffel.com"
        assert hasattr(api, 'api_token')


class TestFlightAPIAggregator:
    def test_aggregator_initialization(self):
        aggregator = FlightAPIAggregator()
        assert len(aggregator.apis) == 3
        assert isinstance(aggregator.apis[0], KiwiAPI)
        assert isinstance(aggregator.apis[1], AmadeusAPI)
        assert isinstance(aggregator.apis[2], DuffelAPI)
