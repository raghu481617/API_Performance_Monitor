import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import Layout from '../components/layout/Layout';
import Dashboard from '../pages/Dashboard';
import ProjectMonitor from '../pages/ProjectMonitor';
import Logs from '../pages/Logs';
import Alerts from '../pages/Alerts';
import Settings from '../pages/Settings';
import Activity from '../pages/Activity';
import Login from '../pages/Login';
import Register from '../pages/Register';
import InviteAccept from '../pages/InviteAccept';
import ProtectedRoute from './ProtectedRoute';
import ProjectGuard from '../components/common/ProjectGuard';

const AppRoutes = () => {
  return (
    <Routes>
      {/* Public Routes */}
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/invite/:token" element={<InviteAccept />} />

      {/* Protected Routes */}
      <Route path="/dashboard" element={<ProtectedRoute><Layout><Dashboard /></Layout></ProtectedRoute>} />
      <Route path="/projects/:id" element={<ProtectedRoute><Layout><ProjectGuard type="monitor"><ProjectMonitor /></ProjectGuard></Layout></ProtectedRoute>} />
      <Route path="/projects/:id/logs" element={<ProtectedRoute><Layout><ProjectGuard type="logs"><Logs /></ProjectGuard></Layout></ProtectedRoute>} />
      <Route path="/projects/:id/alerts" element={<ProtectedRoute><Layout><ProjectGuard type="alerts"><Alerts /></ProjectGuard></Layout></ProtectedRoute>} />
      <Route path="/projects/:id/settings" element={<ProtectedRoute><Layout><ProjectGuard type="settings"><Settings /></ProjectGuard></Layout></ProtectedRoute>} />
      <Route path="/projects/:id/activity" element={<ProtectedRoute><Layout><ProjectGuard type="activity"><Activity /></ProjectGuard></Layout></ProtectedRoute>} />

      {/* Fallbacks */}
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
};

export default AppRoutes;
