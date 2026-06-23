import { Routes, Route, useLocation } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';
import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import SignupPage from './pages/SignupPage';
import DashboardPage from './pages/DashboardPage';
import SearchPage from './pages/SearchPage';
import ResultsPage from './pages/ResultsPage';
import GrowthZonesPage from './pages/GrowthZonesPage';
import InfraProjectsPage from './pages/InfraProjectsPage';
import AIReportsPage from './pages/AIReportsPage';
import WatchlistPage from './pages/WatchlistPage';
import PropertiesPage from './pages/PropertiesPage';
import PropertyDetailPage from './pages/PropertyDetailPage';
import ProfilePage from './pages/ProfilePage';
import AppBackground from './components/AppBackground';

import { PropertyProvider } from './context/PropertyContext';
import { InfrastructureProvider } from './context/InfrastructureContext';
import { AnalysisProvider } from './context/AnalysisContext';

function AppContent() {
  const location = useLocation();
  const isLanding = location.pathname === '/';

  return (
    <>
      {!isLanding && <AppBackground />}
      <AnimatePresence mode="wait">
        <Routes location={location} key={location.pathname}>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/signup" element={<SignupPage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/search" element={<SearchPage />} />
          <Route path="/results" element={<ResultsPage />} />
          <Route path="/growth-zones" element={<GrowthZonesPage />} />
          <Route path="/infrastructure" element={<InfraProjectsPage />} />
          <Route path="/reports" element={<AIReportsPage />} />
          <Route path="/watchlist" element={<WatchlistPage />} />
          <Route path="/properties" element={<PropertiesPage />} />
          <Route path="/property/:id" element={<PropertyDetailPage />} />
          <Route path="/profile" element={<ProfilePage />} />
        </Routes>
      </AnimatePresence>
    </>
  );
}

function App() {
  return (
    <PropertyProvider>
      <InfrastructureProvider>
        <AnalysisProvider>
          <AppContent />
        </AnalysisProvider>
      </InfrastructureProvider>
    </PropertyProvider>
  );
}

export default App;
