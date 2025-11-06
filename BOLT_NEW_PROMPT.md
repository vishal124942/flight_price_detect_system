# Flight Price Monitor - Frontend Development Prompt for Bolt.new

## Project Overview
Build a **modern, production-ready React frontend** for a flight price monitoring system that detects price drops and error fares. The frontend must have a **beautiful, professional design** with gradient backgrounds, animations, and glassmorphism effects suitable for client delivery.

---

## 🎨 Design Requirements

### Visual Design System
- **Color Scheme**: Purple/indigo gradient theme
  - Primary gradient: `linear-gradient(135deg, #667eea 0%, #764ba2 100%)`
  - Blue gradient: `linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)`
  - Green gradient: `linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)`
  - Yellow/Orange gradient: `linear-gradient(135deg, #fa709a 0%, #fee140 100%)`
  - Background: `bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100`

### UI Components Style
- **Cards**: White with 80% opacity, backdrop blur (glassmorphism effect)
- **Hover Effects**: Scale 105%, shadow enhancement, smooth transitions (200-300ms)
- **Animations**: Fade-in on page load, slide-in for list items
- **Typography**: Inter font family, gradient text for headers
- **Icons**: React Icons (Fi prefix from react-icons/fi)
- **Borders**: Rounded corners (rounded-xl, rounded-2xl)
- **Shadows**: Layered shadows with color tints (shadow-lg shadow-indigo-500/50)

---

## 🛠️ Tech Stack

### Required Dependencies
```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "axios": "^1.6.0",
    "react-icons": "^5.0.0",
    "date-fns": "^3.0.0",
    "recharts": "^2.10.0"
  },
  "devDependencies": {
    "tailwindcss": "^3.4.0",
    "autoprefixer": "^10.4.16",
    "postcss": "^8.4.31",
    "vite": "^5.0.0",
    "@vitejs/plugin-react": "^4.2.0",
    "typescript": "^5.3.0"
  }
}
```

**IMPORTANT**: Use **Tailwind CSS v3.4** (NOT v4) for proper gradient utility class generation.

---

## 🌐 API Integration

### Base URL Configuration
```typescript
// src/services/api.ts
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
```

### API Endpoints & Data Structures

#### 1. **Dashboard Statistics**
```typescript
// GET /dashboard/stats
// Response:
{
  "total_routes": number,      // Total monitored routes
  "active_routes": number,     // Currently active routes
  "total_alerts": number,      // All-time alert count
  "recent_alerts": number      // Alerts in last 24 hours
}
```

#### 2. **List Monitored Routes**
```typescript
// GET /routes?active_only=true
// Query Parameters:
// - active_only: boolean (default: true)

// Response: Array of MonitoredRoute
interface MonitoredRoute {
  id: number;
  origin: string;                // IATA airport code (e.g., "JFK")
  destination: string;           // IATA airport code (e.g., "LAX")
  departure_date: string;        // ISO datetime string
  return_date: string | null;    // ISO datetime or null
  cabin_class: string;           // "economy" | "business" | "first"
  adults: number;                // 1-9
  children: number;              // 0-9
  infants: number;               // 0-9
  drop_threshold: number;        // Percentage (e.g., 15.0 = 15%)
  is_active: boolean;
  created_at: string;            // ISO datetime string
}

// Example Response:
[
  {
    "id": 1,
    "origin": "JFK",
    "destination": "LAX",
    "departure_date": "2025-12-20T10:00:00",
    "return_date": "2025-12-27T18:00:00",
    "cabin_class": "economy",
    "adults": 2,
    "children": 0,
    "infants": 0,
    "drop_threshold": 15.0,
    "is_active": true,
    "created_at": "2025-11-05T12:00:00"
  }
]
```

#### 3. **Create Monitored Route**
```typescript
// POST /routes
// Request Body:
interface CreateRouteRequest {
  origin: string;                // Required, IATA code
  destination: string;           // Required, IATA code
  departure_date: string;        // Required, ISO datetime
  return_date?: string | null;   // Optional
  cabin_class?: string;          // Optional, default: "economy"
  adults?: number;               // Optional, default: 1, range: 1-9
  children?: number;             // Optional, default: 0, range: 0-9
  infants?: number;              // Optional, default: 0, range: 0-9
  drop_threshold?: number;       // Optional, default: 15.0, range: 0-100
}

// Response: MonitoredRoute (same structure as above)
// Status Code: 201 Created
```

#### 4. **Get Single Route**
```typescript
// GET /routes/{route_id}
// Path Parameter: route_id (integer)
// Response: MonitoredRoute
// Error: 404 if not found
```

#### 5. **Delete Route**
```typescript
// DELETE /routes/{route_id}
// Path Parameter: route_id (integer)
// Response: No content
// Status Code: 204 No Content
// Error: 404 if not found
// Note: This deactivates the route (sets is_active = false)
```

#### 6. **List Price Alerts**
```typescript
// GET /alerts?route_id={id}&limit={limit}
// Query Parameters:
// - route_id: integer (optional, filter by route)
// - limit: integer (optional, default: 50, max results)

// Response: Array of PriceAlert
interface PriceAlert {
  id: number;
  route_id: number;
  alert_type: string;            // "price_drop" | "error_fare"
  old_price: number | null;      // Previous price (null for first alert)
  new_price: number;             // Current/new price
  drop_percentage: number | null; // Percentage drop (null for error_fare)
  currency: string;              // "USD", "EUR", etc.
  airline: string | null;        // Airline name or code
  booking_url: string | null;    // Deep link to booking
  message: string;               // Human-readable alert message
  channels_sent: string[];       // ["telegram", "email", "webhook"]
  is_sent: boolean;              // Notification delivery status
  created_at: string;            // ISO datetime string
}

// Example Response:
[
  {
    "id": 1,
    "route_id": 1,
    "alert_type": "price_drop",
    "old_price": 450.00,
    "new_price": 350.00,
    "drop_percentage": 22.22,
    "currency": "USD",
    "airline": "American Airlines",
    "booking_url": "https://example.com/book/123",
    "message": "Price dropped 22% from $450 to $350 on JFK → LAX",
    "channels_sent": ["telegram", "email"],
    "is_sent": true,
    "created_at": "2025-11-05T14:30:00"
  },
  {
    "id": 2,
    "route_id": 1,
    "alert_type": "error_fare",
    "old_price": null,
    "new_price": 89.00,
    "drop_percentage": null,
    "currency": "USD",
    "airline": "Delta",
    "booking_url": "https://example.com/book/456",
    "message": "🔥 Potential error fare detected: $89 (60% below baseline)",
    "channels_sent": ["telegram", "email", "webhook"],
    "is_sent": true,
    "created_at": "2025-11-05T16:45:00"
  }
]
```

#### 7. **Get Single Alert**
```typescript
// GET /alerts/{alert_id}
// Path Parameter: alert_id (integer)
// Response: PriceAlert
// Error: 404 if not found
```

#### 8. **Health Check**
```typescript
// GET /health
// Response:
{
  "status": "healthy",
  "timestamp": "2025-11-05T12:00:00"
}
```

---

## 📱 Page Structure & Features

### 1. **Dashboard Page** (`/dashboard`)

**Layout:**
- Hero section with gradient header "Flight Price Monitor"
- 4 stat cards in a responsive grid
- Recent alerts section (last 5 alerts)
- Optional: Price trend chart using Recharts

**Stat Cards (with color-coded gradients):**
1. **Total Routes** - Purple gradient icon with plane symbol
2. **Active Monitoring** - Blue gradient icon with eye symbol
3. **Total Alerts** - Green gradient icon with bell symbol
4. **Recent Alerts (24h)** - Orange gradient icon with trending icon

**Each Stat Card Must Have:**
- Large number display (text-3xl or text-4xl)
- Label text
- Gradient icon circle (12x12 or 16x16)
- Hover effect: scale-105, enhanced shadow
- Glassmorphism background

**Recent Alerts Display:**
- Show last 5 alerts in cards
- Each card shows: route, price change, percentage, timestamp
- Color-coded by type (blue for price_drop, orange for error_fare)
- "View All Alerts" button linking to /alerts

---

### 2. **Routes Page** (`/routes`)

**Features:**
- "Add New Route" button (opens modal)
- Grid of route cards (responsive: 1 col mobile, 2 col tablet, 3 col desktop)
- Each route card shows:
  - Origin → Destination with arrow icon
  - Departure & return dates (formatted with date-fns)
  - Passenger count (adults, children, infants)
  - Cabin class badge
  - Drop threshold badge
  - "Monitoring" pulse indicator
  - Delete button (trash icon)

**Add Route Modal:**
- Form with fields matching CreateRouteRequest interface
- Airport code inputs (3-letter validation)
- Date pickers for departure/return
- Number inputs for passengers
- Dropdown for cabin class (economy, business, first)
- Slider or number input for drop threshold (0-100%)
- Submit button with loading state
- Cancel button

**Validation Rules:**
- Origin/Destination: Required, 3 uppercase letters
- Departure date: Required, must be future date
- Return date: Optional, must be after departure if provided
- Adults: 1-9
- Children: 0-9
- Infants: 0-9
- Drop threshold: 0-100

---

### 3. **Alerts Page** (`/alerts`)

**Features:**
- Statistics overview (3 cards: Total, Price Drops, Error Fares)
- Filter buttons: All | Price Drops | Error Fares
- Refresh button
- List of alert cards (newest first)

**Alert Card Design:**
- Icon based on type (trending down for price_drop, zap for error_fare)
- Alert type badge with color
- Message text (large, prominent)
- Price comparison display:
  - Old price (strikethrough if exists)
  - New price (large, green)
  - Drop percentage (if exists)
- Airline badge
- Booking URL as "Book Now" button (gradient, external link icon)
- Notification status indicator
- Timestamp (formatted with date-fns: "Nov 5, 2:30 PM")
- Bottom gradient progress bar on hover

**Empty State:**
- Icon (bell)
- "No Alerts Yet" message
- Descriptive text

---

### 4. **Navigation Layout**

**Sidebar (Desktop):**
- Fixed left sidebar, 256px width
- Glassmorphism background (white/80% with backdrop-blur)
- Logo section at top:
  - Gradient icon (plane emoji or icon)
  - "FlightWatch" text with gradient
  - "Price Monitor" subtitle
- Navigation links:
  - Dashboard (home icon)
  - Routes (map pin icon)
  - Alerts (bell icon)
- Active state: gradient background, white text, shadow
- Inactive state: gray text, hover indigo background
- Footer section:
  - Version info
  - "System Online" with green pulse dot

**Mobile Navigation:**
- Top header bar (fixed)
- Hamburger menu button
- Slide-in sidebar overlay
- Backdrop blur overlay when open

---

## 🎨 Component Styling Guidelines

### Custom CSS Classes (add to index.css)
```css
.gradient-bg {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.gradient-blue {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.gradient-green {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.gradient-yellow {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
}

.animate-fade-in {
  animation: fadeIn 0.5s ease-in;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.animate-slide-in {
  animation: slideIn 0.4s ease-out;
}

@keyframes slideIn {
  from { opacity: 0; transform: translateX(-20px); }
  to { opacity: 1; transform: translateX(0); }
}
```

### Common Tailwind Patterns
```tsx
// Glassmorphism Card
<div className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300">

// Gradient Text Header
<h1 className="text-4xl font-bold bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">

// Gradient Icon Circle
<div className="w-12 h-12 gradient-bg rounded-xl flex items-center justify-center shadow-lg">

// Gradient Button
<button className="px-6 py-3 gradient-bg text-white font-semibold rounded-xl hover:shadow-lg hover:shadow-indigo-500/50 transition-all duration-200 transform hover:scale-105">

// Stat Number
<p className="text-4xl font-bold text-gray-900">

// Badge
<span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-bold bg-gradient-to-r from-blue-400 to-indigo-500 text-white">
```

---

## 🔄 State Management & Data Fetching

### API Service Layer
```typescript
// src/services/api.ts
import axios from 'axios';

const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
  headers: { 'Content-Type': 'application/json' }
});

export const apiService = {
  // Dashboard
  getDashboardStats: () => api.get('/dashboard/stats'),
  
  // Routes
  getRoutes: (activeOnly = true) => 
    api.get('/routes', { params: { active_only: activeOnly } }),
  getRoute: (id: number) => api.get(`/routes/${id}`),
  createRoute: (data: CreateRouteRequest) => api.post('/routes', data),
  deleteRoute: (id: number) => api.delete(`/routes/${id}`),
  
  // Alerts
  getAlerts: (routeId?: number, limit = 50) => 
    api.get('/alerts', { params: { route_id: routeId, limit } }),
  getAlert: (id: number) => api.get(`/alerts/${id}`),
  
  // Health
  healthCheck: () => api.get('/health')
};
```

### React Hooks Pattern
```tsx
// Example for Dashboard
const [stats, setStats] = useState(null);
const [loading, setLoading] = useState(true);
const [error, setError] = useState(null);

useEffect(() => {
  const fetchData = async () => {
    try {
      setLoading(true);
      const response = await apiService.getDashboardStats();
      setStats(response.data);
    } catch (err) {
      setError('Failed to load data');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };
  fetchData();
}, []);
```

---

## 🚨 Error Handling & Loading States

### Loading States
- Skeleton screens with pulse animation
- Spinner for buttons during submission
- Disabled state for forms during API calls

### Error States
- Gradient error cards (red theme)
- Retry buttons
- Clear error messages
- Console logging for debugging

### Empty States
- Icon + message for empty lists
- Call-to-action button (e.g., "Add Your First Route")

---

## 📝 Additional Requirements

1. **Responsive Design**: Mobile-first, works perfectly on all screen sizes
2. **TypeScript**: Use TypeScript for all components
3. **Accessibility**: Proper ARIA labels, keyboard navigation
4. **Performance**: Lazy loading, code splitting
5. **Date Formatting**: Use date-fns for all date displays
6. **Form Validation**: Client-side validation before API calls
7. **Notifications**: Toast/snackbar for success/error messages
8. **Deep Links**: Handle booking URLs properly (open in new tab)

---

## 🎯 Success Criteria

The frontend is complete when:
- ✅ All 3 pages (Dashboard, Routes, Alerts) are fully functional
- ✅ All API endpoints are integrated correctly
- ✅ Beautiful gradient design matches specifications
- ✅ Smooth animations on all interactions
- ✅ Fully responsive (mobile, tablet, desktop)
- ✅ Error handling and loading states everywhere
- ✅ TypeScript with proper type definitions
- ✅ Clean, organized code structure

---

## 🚀 Quick Start Commands

```bash
npm install
npm run dev        # Development server
npm run build      # Production build
npm run preview    # Preview production build
```

---

## 📦 Environment Variables

```env
REACT_APP_API_URL=http://localhost:8000
```

For Docker deployment, the API URL will be automatically handled by the Nginx proxy configuration.

---

**Note**: The backend API is already built and running. Focus on creating a pixel-perfect, production-ready frontend that matches this beautiful design specification!
