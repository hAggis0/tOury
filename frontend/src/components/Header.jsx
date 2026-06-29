import Logo from './Logo';
import Button from './Button';
import { useAuthStore } from '../store/authStore';

function Header() {
  const { isAuthenticated, user, logout, openLoginModal } = useAuthStore();

  return (
    <header className="header">
      <div className="header__inner">
        <a href="#" className="header__brand" aria-label="tÖury home">
          <Logo size="sm" />
        </a>

        <div className="header__actions">
          {isAuthenticated ? (
            <>
              <span className="header__user" title={user?.email}>
                Hi, {user?.full_name || user?.username || 'Traveler'}
              </span>
              <Button variant="ghost" size="sm" onClick={logout} className="header__btn">
                Logout
              </Button>
            </>
          ) : (
            <>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => openLoginModal('login', 'Welcome back to tÖury')}
                className="header__btn"
              >
                Login
              </Button>
              <Button
                variant="gold"
                size="sm"
                onClick={() => openLoginModal('signup', 'Join tÖury and explore Zambia')}
                className="header__btn"
              >
                Sign Up
              </Button>
            </>
          )}
        </div>
      </div>
    </header>
  );
}

export default Header;
