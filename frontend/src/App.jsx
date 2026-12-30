import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import ProtectedRoute from './components/ProtectedRoute';
import { AuthProvider } from './context/AuthContext';
import AdminDashboardPage from './pages/AdminDashboardPage';
import AdminProfessorsPage from './pages/AdminProfessorsPage';
import AdminStudentsPage from './pages/AdminStudentsPage';
import AnnouncementsPage from './pages/AnnouncementsPage';
import AssignmentsPage from './pages/AssignmentsPage';
import ClubsPage from './pages/ClubsPage';
import FeedPage from './pages/FeedPage';
import LoginPage from './pages/LoginPage';
import ProfAttendancePage from './pages/ProfAttendancePage';
import ProfDashboardPage from './pages/ProfDashboardPage';
import ResetPasswordPage from './pages/ResetPasswordPage';
import ResultsPage from './pages/ResultsPage';
import StudentAttendancePage from './pages/StudentAttendancePage';
import StudentDashboardPage from './pages/StudentDashboardPage';
import TimetablePage from './pages/TimetablePage';

function ComingSoon({ title }) {
  return (
    <section className="royal-card">
      <h1 className="font-royal" style={{ color: 'var(--primary)', marginBottom: '6px' }}>
        {title}
      </h1>
      <p style={{ color: 'var(--muted-foreground)' }}>Module view coming in the next commit.</p>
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
            <Route path="/student/profile" element={<StudentDashboardPage />} />
            <Route path="/student/timetable" element={<TimetablePage title="Student Timetable" />} />
            <Route path="/student/attendance" element={<StudentAttendancePage />} />
            <Route path="/student/assignments" element={<AssignmentsPage />} />
            <Route path="/student/announcements" element={<AnnouncementsPage />} />
            <Route path="/student/results" element={<ResultsPage />} />
            <Route path="/student/clubs" element={<ClubsPage />} />
            <Route path="/student/feed" element={<FeedPage />} />
          </Route>

          <Route element={<ProtectedRoute allowedRoles={['professor']} />}>
            <Route path="/professor/profile" element={<ProfDashboardPage />} />
            <Route path="/professor/timetable" element={<TimetablePage title="Teaching Timetable" />} />
            <Route path="/professor/attendance" element={<ProfAttendancePage />} />
            <Route path="/professor/assignments" element={<AssignmentsPage />} />
            <Route path="/professor/announcements" element={<AnnouncementsPage />} />
            <Route path="/professor/results" element={<ResultsPage />} />
            <Route path="/professor/feed" element={<FeedPage />} />
          </Route>

          <Route element={<ProtectedRoute allowedRoles={['admin']} />}>
            <Route path="/admin/profile" element={<AdminDashboardPage />} />
            <Route path="/admin/students" element={<AdminStudentsPage />} />
            <Route path="/admin/professors" element={<AdminProfessorsPage />} />
            <Route path="/admin/timetable" element={<ComingSoon title="Timetable Management" />} />
            <Route path="/admin/announcements" element={<AnnouncementsPage />} />
            <Route path="/admin/feed" element={<FeedPage />} />
          </Route>

          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
