import React, { createContext, useContext, useState, useCallback } from 'react';
import { infrastructureService } from '../services/infrastructureService';

interface InfrastructureContextType {
  infrastructureData: any[];
  infrastructureStats: any | null;
  loading: boolean;
  error: string | null;
  fetchInfrastructure: (location?: string) => Promise<any[]>;
  fetchStats: () => Promise<any>;
  clearError: () => void;
}

const InfrastructureContext = createContext<InfrastructureContextType | undefined>(undefined);

export const InfrastructureProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [infrastructureData, setInfrastructureData] = useState<any[]>([]);
  const [infrastructureStats, setInfrastructureStats] = useState<any | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const fetchInfrastructure = useCallback(async (location?: string) => {
    setLoading(true);
    setError(null);
    try {
      const data = await infrastructureService.getInfrastructure(location);
      setInfrastructureData(data || []);
      setLoading(false);
      return data || [];
    } catch (err: any) {
      console.error('[InfraContext] Fetch failed, using fallback:', err.message);
      // Fallback Kerala infrastructure data
      const fallback = [
        { id: 1, project_name: 'Kochi Metro Phase 2', project_type: 'Metro', location: 'Kochi', status: 'Under Construction', impact_score: 95, latitude: 10.0159, longitude: 76.3419, description: 'Extension to Kakkanad IT Hub. 11 stations.' },
        { id: 2, project_name: 'NH66 Widening', project_type: 'Highway', location: 'Kochi', status: 'Under Construction', impact_score: 88, latitude: 10.027, longitude: 76.308, description: '6-lane widening from Edappally to Angamaly.' },
        { id: 3, project_name: 'Vizhinjam Seaport', project_type: 'Port', location: 'Thiruvananthapuram', status: 'Under Construction', impact_score: 94, latitude: 8.38, longitude: 76.93, description: 'Deep-water container transshipment port.' },
        { id: 4, project_name: 'Kochi Airport Expansion', project_type: 'Airport', location: 'Kochi', status: 'Approved', impact_score: 90, latitude: 10.152, longitude: 76.392, description: 'New Terminal 3 with 25M passenger capacity.' },
        { id: 5, project_name: 'Kozhikode Cyberpark Phase 2', project_type: 'IT Park', location: 'Kozhikode', status: 'Under Construction', impact_score: 84, latitude: 11.2588, longitude: 75.7804, description: '50-acre IT park expansion.' },
        { id: 6, project_name: 'Kannur Airport Phase 2', project_type: 'Airport', location: 'Kannur', status: 'Approved', impact_score: 88, latitude: 11.918, longitude: 75.548, description: 'Terminal expansion + cargo hub.' },
        { id: 7, project_name: 'Smart City Kochi', project_type: 'Smart City', location: 'Kochi', status: 'In Progress', impact_score: 82, latitude: 9.966, longitude: 76.243, description: 'Smart roads, digital infra, IoT transport.' },
        { id: 8, project_name: 'Technopark Phase 4', project_type: 'IT Park', location: 'Thiruvananthapuram', status: 'Under Construction', impact_score: 86, latitude: 8.557, longitude: 76.881, description: '100-acre expansion. 25,000+ IT jobs.' },
      ];
      setInfrastructureData(fallback);
      setLoading(false);
      return fallback;
    }
  }, []);

  const fetchStats = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await infrastructureService.getStats();
      setInfrastructureStats(data);
      setLoading(false);
      return data;
    } catch (err: any) {
      console.error('[InfraContext] Stats fetch failed, using fallback');
      const fallback = { total: 29, by_type: { Metro: 8, Highway: 9, 'IT Park': 4, Airport: 2, 'Smart City': 5, Port: 1 }, avg_impact: 84 };
      setInfrastructureStats(fallback);
      setLoading(false);
      return fallback;
    }
  }, []);

  const clearError = () => setError(null);

  return (
    <InfrastructureContext.Provider
      value={{
        infrastructureData,
        infrastructureStats,
        loading,
        error,
        fetchInfrastructure,
        fetchStats,
        clearError,
      }}
    >
      {children}
    </InfrastructureContext.Provider>
  );
};

export const useInfrastructure = () => {
  const context = useContext(InfrastructureContext);
  if (context === undefined) {
    throw new Error('useInfrastructure must be used within an InfrastructureProvider');
  }
  return context;
};
