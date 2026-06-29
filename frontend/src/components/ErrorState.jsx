function ErrorState({ title, message, onRetry, retryLabel = 'Try Again', className = '' }) {
  return (
    <div className={`state state--error ${className}`} role="alert">
      <div className="state__icon" aria-hidden="true">⚠️</div>
      {title && <h3 className="state__title">{title}</h3>}
      {message && <p className="state__message">{message}</p>}
      {onRetry && (
        <button type="button" className="btn btn--primary" onClick={onRetry}>
          {retryLabel}
        </button>
      )}
    </div>
  );
}

export default ErrorState;
