import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import ProtectedRoute from './components/ProtectedRoute';
import { AuthProvider, useAuth } from './context/AuthContext';
import LoginPage from './pages/LoginPage';
import ResetPasswordPage from './pages/ResetPasswordPage';

function PortalStub({ title, subtitle }) {
  const { user } = useAuth();
  return (
    <section className="royal-card">
      <h1 className="font-royal" style={{ color: 'var(--primary)', marginBottom: '8px' }}>
        {title}
      </h1>
      <p style={{ color: 'var(--muted-foreground)' }}>
        Welcome, <strong>{user?.name}</strong> ({user?.role}). {subtitle}
      </p>
    </section>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/reset-password" element={<ResetPasswordPage />} />

          <Route element={<ProtectedRoute allowedRoles={['student']} />}>
            <Route
              path="/student/profile"
              element={
                <PortalStub
                  title="Student Smart Dashboard"
                  subtitle="Phase 0 shell ready — dashboard cards coming next."
                />
              }
            />
          </Route>

          <Route element={<ProtectedRoute allowedRoles={['professor']} />}>
            <Route
              path="/professor/profile"
              element={
                <PortalStub
                  title="Professor Portal"
                  subtitle="Phase 0 shell ready — faculty modules coming next."
                />
              }
            />
          </Route>

          <Route element={<ProtectedRoute allowedRoles={['admin']} />}>
            <Route
              path="/admin/profile"
              element={
                <PortalStub
                  title="Admin Command Center"
                  subtitle="Phase 0 shell ready — management portals coming next."
                />
              }
            />
          </Route>

          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
