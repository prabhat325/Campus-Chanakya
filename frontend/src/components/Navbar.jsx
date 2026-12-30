import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Navbar.css';

const NAV_LINKS_BY_ROLE = {
  student: [
    { to: '/student/profile', label: 'Profile', icon: 'fa-user-graduate' },
    { to: '/student/timetable', label: 'Timetable', icon: 'fa-calendar-days' },
    { to: '/student/attendance', label: 'Attendance', icon: 'fa-clipboard-check' },
    { to: '/student/assignments', label: 'Assignments', icon: 'fa-book-open' },
    { to: '/student/announcements', label: 'Notices', icon: 'fa-scroll' },
    { to: '/student/results', label: 'Results', icon: 'fa-award' },
    { to: '/student/clubs', label: 'Clubs', icon: 'fa-users' },
    { to: '/student/feed', label: 'Feed', icon: 'fa-comments' },
  ],
  professor: [
    { to: '/professor/profile', label: 'Profile', icon: 'fa-chalkboard-user' },
    { to: '/professor/timetable', label: 'Timetable', icon: 'fa-calendar-days' },
    { to: '/professor/attendance', label: 'Attendance', icon: 'fa-clipboard-check' },
    { to: '/professor/assignments', label: 'Assignments', icon: 'fa-book-open' },
    { to: '/professor/announcements', label: 'Notices', icon: 'fa-scroll' },
    { to: '/professor/results', label: 'Results', icon: 'fa-award' },
    { to: '/professor/feed', label: 'Feed', icon: 'fa-comments' },
  ],
  admin: [
    { to: '/admin/profile', label: 'Dashboard', icon: 'fa-crown' },
    { to: '/admin/students', label: 'Students', icon: 'fa-user-graduate' },
    { to: '/admin/professors', label: 'Faculty', icon: 'fa-chalkboard-user' },
    { to: '/admin/timetable', label: 'Timetable', icon: 'fa-calendar-days' },
    { to: '/admin/announcements', label: 'Notices', icon: 'fa-scroll' },
    { to: '/admin/feed', label: 'Moderation', icon: 'fa-shield-halved' },
  ],
};

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  if (!user) return null;
  const links = NAV_LINKS_BY_ROLE[user.role] || [];

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <header className="cc-navbar">
      <div className="cc-navbar-border" />
      <div className="cc-navbar-content">
        <div className="cc-nav-left">
          <i className="fa-solid fa-crown cc-crown-icon" aria-hidden="true" />
          <span className="cc-brand font-royal">CAMPUS CHANAKYA</span>
        </div>

        <nav className="cc-nav-links" aria-label="Main navigation">
          {links.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `cc-nav-link ${isActive ? 'cc-nav-link-active' : ''}`
              }
            >
              <i className={`fa-solid ${item.icon}`} aria-hidden="true" />
              <span>{item.label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="cc-nav-right">
          <span className="cc-user-pill">
            <i className="fa-solid fa-shield-halved" aria-hidden="true" />
            <span>{user.name}</span>
          </span>
          <button type="button" className="cc-logout-btn" onClick={handleLogout}>
            <i className="fa-solid fa-right-from-bracket" aria-hidden="true" />
            <span>Logout</span>
          </button>
        </div>
      </div>
    </header>
  );
}
