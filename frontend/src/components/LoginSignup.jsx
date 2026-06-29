import { useEffect, useState } from 'react';
import { useAuthStore } from '../store/authStore';
import Button from './Button';

function LoginSignup() {
  const {
    modalOpen,
    modalTab,
    modalMessage,
    closeLoginModal,
    setModalTab,
    login,
    signup,
  } = useAuthStore();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!modalOpen) {
      setEmail('');
      setPassword('');
      setError('');
      setLoading(false);
    }
  }, [modalOpen]);

  useEffect(() => {
    const onKeyDown = (e) => {
      if (e.key === 'Escape' && modalOpen) closeLoginModal();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [modalOpen, closeLoginModal]);

  if (!modalOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      if (modalTab === 'signup') {
        await signup(email, password);
      } else {
        await login(email, password);
      }
    } catch (err) {
      setError(err.message || 'Something went wrong. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const switchTab = (tab) => {
    setModalTab(tab);
    setError('');
  };

  return (
    <div
      className="modal-overlay"
      role="presentation"
      onClick={closeLoginModal}
    >
      <div
        className="modal auth-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="auth-modal-title"
        onClick={(e) => e.stopPropagation()}
      >
        <button
          type="button"
          className="modal__close"
          onClick={closeLoginModal}
          aria-label="Close"
        >
          ×
        </button>

        <div className="auth-modal__brand">
          <span className="auth-modal__logo">
            t<span className="logo__umlaut">Ö</span>ury
          </span>
        </div>

        <h2 id="auth-modal-title" className="modal__title">
          {modalMessage}
        </h2>

        <div className="modal__tabs" role="tablist">
          <button
            type="button"
            role="tab"
            aria-selected={modalTab === 'login'}
            className={`modal__tab${modalTab === 'login' ? ' modal__tab--active' : ''}`}
            onClick={() => switchTab('login')}
          >
            Login
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={modalTab === 'signup'}
            className={`modal__tab${modalTab === 'signup' ? ' modal__tab--active' : ''}`}
            onClick={() => switchTab('signup')}
          >
            Sign Up
          </button>
        </div>

        <form className="modal__form" onSubmit={handleSubmit}>
          <label className="modal__field">
            <span>Email</span>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              autoComplete="email"
              required
            />
          </label>

          <label className="modal__field">
            <span>Password</span>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={
                modalTab === 'signup'
                  ? 'Min. 8 chars, 1 uppercase, 1 number'
                  : 'Your password'
              }
              autoComplete={modalTab === 'signup' ? 'new-password' : 'current-password'}
              required
              minLength={modalTab === 'signup' ? 8 : 1}
            />
          </label>

          {error && (
            <p className="modal__error" role="alert">
              {error}
            </p>
          )}

          <Button
            type="submit"
            variant="primary"
            size="lg"
            loading={loading}
            disabled={loading}
            className="modal__submit"
          >
            {modalTab === 'signup' ? 'Create account' : 'Sign in'}
          </Button>
        </form>

        <p className="modal__switch">
          {modalTab === 'login' ? (
            <>
              New to tÖury?{' '}
              <button type="button" onClick={() => switchTab('signup')}>
                Sign up
              </button>
            </>
          ) : (
            <>
              Already have an account?{' '}
              <button type="button" onClick={() => switchTab('login')}>
                Log in
              </button>
            </>
          )}
        </p>
      </div>
    </div>
  );
}

export default LoginSignup;
