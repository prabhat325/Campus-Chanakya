import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Navbar.css';

const SIDEBAR_LINKS_BY_ROLE = {
  student: [
    { to: '/student/profile', label: 'Dashboard', icon: 'fa-house' },
    { to: '/student/assignments', label: 'Assignments', icon: 'fa-book-open' },
    { to: '/student/timetable', label: 'Timetable', icon: 'fa-calendar-days' },
    { to: '/student/results', label: 'Results', icon: 'fa-chart-column' },
    { to: '/student/announcements', label: 'Announcements', icon: 'fa-file-lines' },
    { to: '/student/clubs', label: 'Clubs', icon: 'fa-users' },
    { to: '/student/attendance', label: 'Attendance', icon: 'fa-circle-check' },
    { to: '/student/feed', label: 'Clean Feed', icon: 'fa-rss' },
    { to: '/reset-password', label: 'Reset Password', icon: 'fa-key' },
  ],
  professor: [
    { to: '/professor/profile', label: 'Dashboard', icon: 'fa-house' },
    { to: '/professor/assignments', label: 'Assignments', icon: 'fa-book-open' },
    { to: '/professor/timetable', label: 'Timetable', icon: 'fa-calendar-days' },
    { to: '/professor/results', label: 'Results', icon: 'fa-chart-column' },
    { to: '/professor/announcements', label: 'Announcements', icon: 'fa-file-lines' },
    { to: '/professor/attendance', label: 'Attendance', icon: 'fa-circle-check' },
    { to: '/professor/feed', label: 'Clean Feed', icon: 'fa-rss' },
    { to: '/reset-password', label: 'Reset Password', icon: 'fa-key' },
  ],
  admin: [
    { to: '/admin/profile', label: 'Admin Home', icon: 'fa-house' },
    { to: '/admin/students', label: 'Students', icon: 'fa-user-graduate' },
    { to: '/admin/professors', label: 'Faculty', icon: 'fa-chalkboard-user' },
    { to: '/admin/timetable', label: 'Timetable', icon: 'fa-calendar-days' },
    { to: '/admin/announcements', label: 'Notices', icon: 'fa-file-lines' },
    { to: '/admin/feed', label: 'Moderation', icon: 'fa-shield-halved' },
    { to: '/reset-password', label: 'Reset Password', icon: 'fa-key' },
  ],
};

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  if (!user) return null;
  const links = SIDEBAR_LINKS_BY_ROLE[user.role] || [];

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <>
      <header className="cc-navbar">
        <div className="cc-navbar-border" />
        <div className="cc-navbar-content">
          <div className="cc-nav-left">
            <i className="fa-solid fa-crown cc-crown-icon" aria-hidden="true" />
            <span className="cc-brand font-royal">CAMPUS CHANAKYA</span>
          </div>

          <div className="cc-nav-right">
            <span className="cc-welcome-text">Welcome, {user.name}</span>
            <button type="button" className="cc-logout-btn" onClick={handleLogout}>
              Logout
            </button>
          </div>
        </div>
      </header>

      <aside className="cc-sidebar" aria-label="Portal sidebar">
        {links.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            title={item.label}
            aria-label={item.label}
            className={({ isActive }) =>
              `cc-sidebar-link ${isActive ? 'cc-sidebar-link-active' : ''}`
            }
          >
            <i className={`fa-solid ${item.icon}`} aria-hidden="true" />
          </NavLink>
        ))}
      </aside>
    </>
  );
}
