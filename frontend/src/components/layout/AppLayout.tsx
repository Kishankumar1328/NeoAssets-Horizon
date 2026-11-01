import React, { useState, useEffect } from 'react';
import { Outlet, useNavigate } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { Header } from './Header';
import { plantsApi } from '../../services/api';
import { Plant, User } from '../../types';

export const AppLayout: React.FC = () => {
  const navigate = useNavigate();
  const [user, setUser] = useState<User | null>(null);
  const [plants, setPlants] = useState<Plant[]>([]);
  const [selectedPlant, setSelectedPlant] = useState<string>('all');

  useEffect(() => {
    const rawUser = localStorage.getItem('neobram_user');
    const token = localStorage.getItem('neobram_token');
    if (!token) {
      navigate('/login');
      return;
    }
    if (rawUser) {
      try {
        setUser(JSON.parse(rawUser));
      } catch (e) {
        console.error(e);
      }
    }

    plantsApi.list().then(setPlants).catch(console.error);
  }, [navigate]);

  const handleLogout = () => {
    localStorage.removeItem('neobram_token');
    localStorage.removeItem('neobram_user');
    navigate('/login');
  };

  return (
    <div className="min-h-screen w-full flex bg-[#eef0f4] text-[#202023] font-sans antialiased">
      {/* Full-Height Dark Left Sidebar */}
      <Sidebar />

      {/* Full-Screen Main Content Workspace */}
      <div className="flex-1 flex flex-col min-w-0 min-h-screen overflow-hidden bg-[#eef0f4]">
        <Header
          user={user}
          onLogout={handleLogout}
          selectedPlant={selectedPlant}
          onPlantChange={setSelectedPlant}
          plants={plants}
        />
        <main className="flex-1 overflow-y-auto px-6 sm:px-8 py-6">
          <Outlet context={{ selectedPlant, plants }} />
        </main>
      </div>
    </div>
  );
};
