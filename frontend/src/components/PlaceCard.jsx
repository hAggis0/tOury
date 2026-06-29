import { useEffect, useState } from 'react';
import { useAuthStore } from '../store/authStore';
import LoadingSpinner from './LoadingSpinner';

function PlaceCard({
  place,
  categoryName,
  isFavorite = false,
  isSaving = false,
  onToggleFavorite,
}) {
  const requireAuth = useAuthStore((s) => s.requireAuth);
  const [heartAnimating, setHeartAnimating] = useState(false);
  const [imageLoaded, setImageLoaded] = useState(false);
  const [imageError, setImageError] = useState(false);

  const {
    name,
    description,
    entry_fee,
    cover_image,
    city,
    province,
    average_rating,
    total_reviews,
    verified,
  } = place;

  const location = [city, province].filter(Boolean).join(', ');
  const rating = average_rating != null ? Number(average_rating) : null;
  const reviewCount = total_reviews ?? 0;

  const handleProtectedAction = (action) => {
    requireAuth(action);
  };

  const handleFavoriteClick = () => {
    requireAuth(() => {
      setHeartAnimating(true);
      onToggleFavorite?.(place.id);
      window.setTimeout(() => setHeartAnimating(false), 350);
    });
  };

  const formatFee = (fee) => {
    if (!fee) return 'Free / Contact venue';
    if (/zmw/i.test(fee)) return fee;
    return `${fee} ZMW`;
  };

  return (
    <article className="feed-card">
      <div className="feed-card__header">
        <div className="feed-card__avatar" aria-hidden="true">
          {name.charAt(0)}
        </div>
        <div className="feed-card__header-text">
          <h2 className="feed-card__title">{name}</h2>
          {location && <p className="feed-card__location">{location}</p>}
        </div>
        {verified && <span className="feed-card__verified">Verified</span>}
        <button
          type="button"
          className={`feed-card__heart${isFavorite ? ' feed-card__heart--active' : ''}${heartAnimating ? ' feed-card__heart--pop' : ''}`}
          onClick={handleFavoriteClick}
          disabled={isSaving}
          aria-label={isFavorite ? 'Remove from favorites' : 'Save to favorites'}
          aria-pressed={isFavorite}
        >
          {isSaving ? (
            <LoadingSpinner size="sm" />
          ) : isFavorite ? (
            '❤️'
          ) : (
            '🤍'
          )}
        </button>
      </div>

      <div className="feed-card__media">
        {cover_image && !imageError ? (
          <>
            {!imageLoaded && (
              <div className="feed-card__image feed-card__image--skeleton" aria-hidden="true" />
            )}
            <img
              src={cover_image}
              alt={name}
              className={`feed-card__image ${imageLoaded ? 'feed-card__image--loaded' : ''}`}
              loading="lazy"
              onLoad={() => setImageLoaded(true)}
              onError={() => {
                setImageError(true);
                setImageLoaded(true);
              }}
              style={{ display: imageLoaded ? 'block' : 'none' }}
            />
          </>
        ) : (
          <div className="feed-card__image feed-card__image--placeholder">
            <span aria-hidden="true">🏞️</span>
          </div>
        )}
        {categoryName && (
          <span className="feed-card__category">{categoryName}</span>
        )}
      </div>

      <div className="feed-card__body">
        <div className="feed-card__stats">
          {rating != null && rating > 0 && (
            <span className="feed-card__rating">
              ⭐ {rating.toFixed(1)}
            </span>
          )}
          <span className="feed-card__fee">{formatFee(entry_fee)}</span>
        </div>

        {description && (
          <p className="feed-card__description">{description}</p>
        )}

        <div className="feed-card__actions">
          <button
            type="button"
            className="feed-card__action feed-card__action--primary"
            onClick={() =>
              handleProtectedAction(() => {
                /* detail view — post-login */
              })
            }
          >
            View Details
          </button>
          <button
            type="button"
            className={`feed-card__action${isFavorite ? ' feed-card__action--saved' : ''}`}
            onClick={handleFavoriteClick}
            disabled={isSaving}
          >
            {isFavorite ? '❤️ Saved' : '❤️ Save to Favorites'}
          </button>
          <button
            type="button"
            className="feed-card__action"
            onClick={() =>
              handleProtectedAction(() => {
                /* reviews — post-login */
              })
            }
          >
            💬 Reviews ({reviewCount})
          </button>
        </div>
      </div>
    </article>
  );
}

export default PlaceCard;
