function EmptyState({ icon, title, message, children, className = '' }) {
  return (
    <div className={`state state--empty ${className}`}>
      {icon && <div className="state__icon" aria-hidden="true">{icon}</div>}
      {title && <h3 className="state__title">{title}</h3>}
      {message && <p className="state__message">{message}</p>}
      {children}
    </div>
  );
}

export default EmptyState;
