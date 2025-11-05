# Frontend User Guide

## Overview

The Flight Price Monitor includes a modern, responsive web interface built with React that allows you to manage monitored routes and view price alerts without using the API directly.

## Features

### Dashboard
- View real-time statistics:
  - Total monitored routes
  - Active routes
  - Total alerts
  - Recent alerts (last 24 hours)
- See the 5 most recent price alerts
- Quick access to all sections

### Routes Management
- **Add New Routes**: Monitor new flight routes with custom parameters
  - Origin/destination airports (IATA codes)
  - Departure and return dates
  - Cabin class selection
  - Passenger counts (adults, children, infants)
  - Custom price drop thresholds
- **View All Routes**: See all your monitored routes with details
- **Delete Routes**: Remove routes you no longer want to monitor
- **Filter by Status**: View active or inactive routes

### Alerts View
- **View All Alerts**: See complete alert history
- **Filter by Type**: 
  - Price Drop alerts
  - Error Fare alerts
- **Alert Details**:
  - Current and previous prices
  - Drop percentage
  - Airline information
  - Booking URLs
  - Notification status

## Accessing the Frontend

### Docker Deployment
When using Docker Compose, the frontend is automatically available at:
```
http://localhost:3000
```

### Local Development
To run the frontend locally for development:

1. **Navigate to frontend directory**
```bash
cd frontend
```

2. **Install dependencies**
```bash
npm install
```

3. **Configure API URL**
Create a `.env` file in the `frontend` directory:
```bash
VITE_API_URL=http://localhost:8000
```

4. **Start development server**
```bash
npm run dev
```

The frontend will be available at `http://localhost:5000`

## Using the Interface

### Adding a New Route

1. Navigate to the **Routes** page
2. Click the **"Add Route"** button
3. Fill in the form:
   - **Origin**: 3-letter airport code (e.g., JFK)
   - **Destination**: 3-letter airport code (e.g., LAX)
   - **Departure Date**: Select from calendar
   - **Return Date** (optional): For round-trip flights
   - **Cabin Class**: Economy, Premium Economy, Business, or First
   - **Passengers**: Number of adults, children, and infants
   - **Drop Threshold**: Percentage drop required to trigger an alert (default: 20%)
4. Click **"Create Route"**

The system will immediately start monitoring this route!

### Viewing Alerts

1. Navigate to the **Alerts** page
2. Use the filter buttons to see:
   - All alerts
   - Price Drop alerts only
   - Error Fare alerts only
3. Click on any alert to see full details
4. If available, click **"Book Now"** to open the booking URL

### Monitoring Dashboard

The Dashboard provides a quick overview:
- **Statistics Cards**: Key metrics at a glance
- **Recent Alerts**: Latest price drops and error fares
- **Refresh Button**: Manually update the data

## Responsive Design

The frontend is fully responsive and works on:
- Desktop computers
- Tablets
- Mobile phones

On mobile devices:
- Use the menu button (☰) to open the navigation sidebar
- Cards and tables adapt to smaller screens
- Touch-friendly buttons and controls

## API Connection

The frontend communicates with the FastAPI backend. If you see an error message:

```
Failed to load data. Please check if the API is running.
```

This means:
1. The backend API is not running
2. The API URL is misconfigured
3. There's a network connectivity issue

**Solution**:
- Ensure the backend is running on port 8000
- Check the `VITE_API_URL` environment variable
- Verify Docker services are all healthy

## Browser Compatibility

Supported browsers:
- Chrome/Edge (latest 2 versions)
- Firefox (latest 2 versions)
- Safari (latest 2 versions)

## Building for Production

To create a production build:

```bash
cd frontend
npm run build
```

The optimized build will be in the `frontend/dist` directory.

## Customization

### Changing Colors
Edit `frontend/tailwind.config.js` to customize the color scheme:

```javascript
theme: {
  extend: {
    colors: {
      primary: {
        // Customize these values
        500: '#your-color',
        600: '#your-color',
        700: '#your-color',
      },
    },
  },
}
```

### Adding Features
The frontend code is organized as:
```
frontend/src/
├── components/      # Reusable UI components
├── pages/           # Page components
├── services/        # API client
└── App.tsx          # Main app and routing
```

## Troubleshooting

### Blank Page
- Check browser console for errors (F12)
- Ensure backend API is running
- Clear browser cache and refresh

### Data Not Loading
- Verify API is accessible at configured URL
- Check network tab in browser DevTools
- Ensure CORS is properly configured in backend

### Slow Performance
- Check if backend API is responding slowly
- Monitor network requests in DevTools
- Verify database and Redis are running

## Security

The frontend includes:
- HTTPS ready (configure reverse proxy)
- XSS protection headers
- Content Security Policy headers
- Secure API communication

For production deployment, always:
1. Use HTTPS
2. Configure proper CORS origins
3. Set up authentication if needed
4. Use environment variables for API URLs
