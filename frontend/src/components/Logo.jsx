function Logo({ className = '', size = 'sm' }) {
  return (
    <span className={`logo logo--${size} ${className}`}>
      t<span className="logo__umlaut">Ö</span>ury
    </span>
  );
}

export default Logo;
