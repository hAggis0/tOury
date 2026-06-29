function LoadingSpinner({ size = 'md', className = '', text }) {
  const sizeClasses = {
    sm: 'spinner--sm',
    md: 'spinner',
    lg: 'spinner--lg',
  };

  const classes = [sizeClasses[size] || sizeClasses.md, className]
    .filter(Boolean)
    .join(' ');

  return (
    <div className="loading-wrapper">
      <div className={classes} aria-hidden="true" />
      {text && <p className="loading-text">{text}</p>}
    </div>
  );
}

export default LoadingSpinner;
