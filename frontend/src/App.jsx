import { BrowserRouter as Router, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { lazy, Suspense } from 'react';
import { Spin, Result, Button } from 'antd';
import ProtectedRoute from './components/ProtectedRoute';
import './App.css';

const HomePage = lazy(() => import('./pages/public/HomePage'));
const LoginPage = lazy(() => import('./pages/public/LoginPage'));
const SetPasswordPage = lazy(() => import('./pages/public/SetPasswordPage'));
const UserDashboard = lazy(() => import('./pages/patient/UserDashboard'));
const MyAppointment = lazy(() => import('./pages/patient/MyAppointment'));
const DoctorDashboard = lazy(() => import('./pages/doctor/DoctorDashboard'));
const ReceptionDashboard = lazy(() => import('./pages/reception/ReceptionDashboard'));

function LegacyRedirect({ to }) {
  const { search, hash } = useLocation();
  return <Navigate replace to={{ pathname: to, search, hash }} />;
}

function App() {
  return (
    <Router>
      <Suspense fallback={<div className="page-loading"><Spin size="large" /></div>}>
      <Routes>
        <Route path="*" element={<Result status="404" title="404" subTitle="Không tìm thấy trang." extra={<Button href="/">Trang chủ</Button>} />} />
        <Route path="/reception/dashboard" element={<ProtectedRoute allowedRoles={['receptionist', 'admin']}><ReceptionDashboard /></ProtectedRoute>} />
        <Route path="/reception" element={<LegacyRedirect to="/reception/dashboard" />} />
        <Route path="/dashboard" element={<LegacyRedirect to="/patient/dashboard" />} />
        <Route path="/my-appointments" element={<LegacyRedirect to="/patient/my-appointments" />} />
        <Route path="/" element={<HomePage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/set-password" element={<SetPasswordPage />} />
        <Route
          path="/patient/dashboard"
          element={
            <ProtectedRoute allowedRoles={['patient']}>
              <UserDashboard />
            </ProtectedRoute>
          }
        />
        <Route
          path="/patient/my-appointments"
          element={
            <ProtectedRoute allowedRoles={['patient']}>
              <MyAppointment />
            </ProtectedRoute>
          }
        />
        <Route
          path="/doctor/dashboard"
          element={
            <ProtectedRoute allowedRoles={['doctor']}>
              <DoctorDashboard />
            </ProtectedRoute>
          }
        />
      </Routes>
      </Suspense>
    </Router>
  );
}

export default App;
