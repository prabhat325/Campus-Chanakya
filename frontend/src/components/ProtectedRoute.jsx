import { Navigate, Outlet } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import Navbar from './Navbar';
import FloatingEmbers from './FloatingEmbers';

export default function ProtectedRoute({ allowedRoles }) {
  const { isAuthenticated, user } = useAuth();

  if (!isAuthenticated || !user) {
    return <Navigate to="/login" replace />;
  }

  if (user.mustChangePassword) {
    return <Navigate to="/reset-password" replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    const homeByRole = {
      student: '/student/profile',
      professor: '/professor/profile',
      admin: '/admin/profile',
    };
    return <Navigate to={homeByRole[user.role] || '/login'} replace />;
  }

  return (
    <div style={{ minHeight: '100vh', position: 'relative' }}>
      <FloatingEmbers />
      <Navbar />
      <main
        style={{
          position: 'relative',
          zIndex: 1,
          maxWidth: '1400px',
          margin: '0 auto',
          padding: '88px 24px 40px',
        }}
      >
        <Outlet />
      </main>
    </div>
  );
}
