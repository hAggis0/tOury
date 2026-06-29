import { useCallback, useEffect, useMemo, useState } from 'react';
import Header from '../components/Header';
import LoginSignup from '../components/LoginSignup';
import PlaceCard from '../components/PlaceCard';
import LoadingSpinner from '../components/LoadingSpinner';
import EmptyState from '../components/EmptyState';
import ErrorState from '../components/ErrorState';
import Button from '../components/Button';
import { useInfiniteScroll } from '../hooks/useInfiniteScroll';
import { useAuthStore } from '../store/authStore';
import {
  addFavorite,
  getCategories,
  getFavorites,
  getPlaces,
  removeFavorite,
  extractErrorMessage,
} from '../services/api';

const TAGLINE = 'From the Great Victoria Falls to Every Wonder in Zambia';
const SUBTAGLINE = 'Discover Zambia\'s hidden gems, national parks, and cultural treasures';
const SEARCH_FIELDS = ['name', 'description', 'city', 'province'];

const CATEGORY_PILLS = [
  { id: null, label: 'All' },
  { id: 'national-parks', label: 'National Parks', keywords: ['national park'] },
  { id: 'museums', label: 'Museums', keywords: ['museum'] },
  { id: 'wildlife', label: 'Wildlife', keywords: ['wildlife', 'safari'] },
  { id: 'natural-wonders', label: 'Natural Wonders', keywords: ['natural', 'falls', 'wonder'] },
];

function resolveCategoryFilter(pill, categories) {
  if (pill.id == null) return null;
  const match = categories.find((cat) =>
    pill.keywords.some((kw) => cat.name.toLowerCase().includes(kw))
  );
  return match?.id ?? pill.id;
}

function Home() {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  const [places, setPlaces] = useState([]);
  const [categories, setCategories] = useState([]);
  const [favoriteIds, setFavoriteIds] = useState(() => new Set());
  const [savingFavoriteId, setSavingFavoriteId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [activePill, setActivePill] = useState(CATEGORY_PILLS[0]);

  useEffect(() => {
    let cancelled = false;

    (async () => {
      try {
        setLoading(true);
        setError(null);
        const [placesData, categoriesData] = await Promise.all([
          getPlaces({ limit: 100 }),
          getCategories().catch(() => []),
        ]);
        if (!cancelled) {
          setPlaces(Array.isArray(placesData) ? placesData : []);
          setCategories(Array.isArray(categoriesData) ? categoriesData : []);
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err.response?.data?.error ||
            'Could not load places. Ensure the backend is running on port 8000.'
          );
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();

    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    let cancelled = false;

    if (!isAuthenticated) {
      setFavoriteIds(new Set());
      return undefined;
    }

    (async () => {
      try {
        const favorites = await getFavorites();
        if (!cancelled) {
          setFavoriteIds(new Set(favorites.map((place) => place.id)));
        }
      } catch {
        if (!cancelled) setFavoriteIds(new Set());
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [isAuthenticated]);

  const handleToggleFavorite = useCallback(async (placeId) => {
    const isFavorite = favoriteIds.has(placeId);
    setSavingFavoriteId(placeId);

    try {
      if (isFavorite) {
        await removeFavorite(placeId);
        setFavoriteIds((prev) => {
          const next = new Set(prev);
          next.delete(placeId);
          return next;
        });
      } else {
        await addFavorite(placeId);
        setFavoriteIds((prev) => new Set(prev).add(placeId));
      }
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSavingFavoriteId(null);
    }
  }, [favoriteIds]);

  const categoryMap = useMemo(
    () => Object.fromEntries(categories.map((c) => [c.id, c.name])),
    [categories]
  );

  const activeCategoryId = useMemo(
    () => resolveCategoryFilter(activePill, categories),
    [activePill, categories]
  );

  // Featured places (highest rated)
  const featuredPlaces = useMemo(() => {
    return places
      .filter(p => p.average_rating && p.average_rating >= 4.5)
      .sort((a, b) => (b.average_rating || 0) - (a.average_rating || 0))
      .slice(0, 3);
  }, [places]);

  // Trending places (most reviews)
  const trendingPlaces = useMemo(() => {
    return places
      .filter(p => p.total_reviews && p.total_reviews > 0)
      .sort((a, b) => (b.total_reviews || 0) - (a.total_reviews || 0))
      .slice(0, 4);
  }, [places]);

  // Recently added (assuming places have an ID that correlates with creation order)
  const recentlyAdded = useMemo(() => {
    return [...places].reverse().slice(0, 4);
  }, [places]);

  const filteredPlaces = useMemo(() => {
    const query = searchQuery.trim().toLowerCase();
    return places.filter((place) => {
      const matchCategory =
        activeCategoryId == null ||
        (typeof activeCategoryId === 'number' && place.category_id === activeCategoryId) ||
        (typeof activeCategoryId === 'string' &&
          categoryMap[place.category_id]
            ?.toLowerCase()
            .includes(activePill.label.toLowerCase().replace(/s$/, '')));

      const matchSearch =
        !query ||
        SEARCH_FIELDS.some((field) =>
          place[field]?.toLowerCase().includes(query)
        );

      return matchCategory && matchSearch;
    });
  }, [places, searchQuery, activeCategoryId, activePill, categoryMap]);

  const filterKey = `${searchQuery}|${activePill.id}`;
  const { visibleItems, hasMore, sentinelRef } = useInfiniteScroll(filteredPlaces, {
    pageSize: 4,
    resetKey: filterKey,
  });

  const hasActiveFilters =
    Boolean(searchQuery.trim()) || activePill.id !== CATEGORY_PILLS[0].id;

  const clearFilters = useCallback(() => {
    setSearchQuery('');
    setActivePill(CATEGORY_PILLS[0]);
  }, []);

  const retryLoad = useCallback(() => {
    setLoading(true);
    setError(null);
    (async () => {
      try {
        const [placesData, categoriesData] = await Promise.all([
          getPlaces({ limit: 100 }),
          getCategories().catch(() => []),
        ]);
        setPlaces(Array.isArray(placesData) ? placesData : []);
        setCategories(Array.isArray(categoriesData) ? categoriesData : []);
      } catch (err) {
        setError(
          err.response?.data?.error ||
          'Could not load places. Ensure the backend is running on port 8000.'
        );
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  return (
    <div className="app">
      <Header />
      <LoginSignup />

      <section className="hero">
        <div className="hero__content">
          <h1 className="hero__title">
            <span className="logo logo--lg">t<span className="logo__umlaut">Ö</span>ury</span>
          </h1>
          <p className="hero__tagline">{TAGLINE}</p>
          <p className="hero__subtagline">{SUBTAGLINE}</p>

          <div className="hero__search">
            <svg
              className="hero__search-icon"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              aria-hidden="true"
            >
              <circle cx="11" cy="11" r="7" />
              <path d="M20 20l-3-3" />
            </svg>
            <input
              type="search"
              className="hero__search-input"
              placeholder="Search places by name…"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              aria-label="Search places by name"
            />
            {searchQuery && (
              <button
                type="button"
                className="hero__search-clear"
                onClick={() => setSearchQuery('')}
                aria-label="Clear search"
              >
                ×
              </button>
            )}
          </div>

          <div className="hero__filters" role="group" aria-label="Filter by category">
            {CATEGORY_PILLS.map((pill) => (
              <button
                key={pill.label}
                type="button"
                className={`pill${activePill.id === pill.id ? ' pill--active' : ''}`}
                onClick={() => setActivePill(pill)}
              >
                {pill.label}
              </button>
            ))}
          </div>

          <div className="hero__cta">
            <Button variant="gold" size="lg" onClick={() => setActivePill(CATEGORY_PILLS[0])}>
              Explore All Places
            </Button>
          </div>
        </div>
      </section>

      {/* Featured Destinations Section */}
      {!loading && !error && featuredPlaces.length > 0 && (
        <section className="section section--featured">
          <div className="section__container">
            <div className="section__header">
              <h2 className="section__title">Featured Destinations</h2>
              <p className="section__subtitle">Top-rated places loved by travelers</p>
            </div>
            <div className="section__grid section__grid--featured">
              {featuredPlaces.map((place) => (
                <PlaceCard
                  key={place.id}
                  place={place}
                  categoryName={categoryMap[place.category_id]}
                  isFavorite={favoriteIds.has(place.id)}
                  isSaving={savingFavoriteId === place.id}
                  onToggleFavorite={handleToggleFavorite}
                />
              ))}
            </div>
          </div>
        </section>
      )}

      {/* Popular Categories Section */}
      {!loading && !error && categories.length > 0 && (
        <section className="section section--categories">
          <div className="section__container">
            <div className="section__header">
              <h2 className="section__title">Explore Categories</h2>
              <p className="section__subtitle">Find your next adventure</p>
            </div>
            <div className="categories-grid">
              {categories.slice(0, 6).map((category) => (
                <button
                  key={category.id}
                  type="button"
                  className="category-card"
                  onClick={() => {
                    setSearchQuery('');
                    setActivePill({ id: category.id, label: category.name, keywords: [] });
                  }}
                >
                  <span className="category-card__icon">📍</span>
                  <span className="category-card__name">{category.name}</span>
                </button>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* Trending Places Section */}
      {!loading && !error && trendingPlaces.length > 0 && (
        <section className="section section--trending">
          <div className="section__container">
            <div className="section__header">
              <h2 className="section__title">Trending Now</h2>
              <p className="section__subtitle">Most popular places this month</p>
            </div>
            <div className="section__grid section__grid--trending">
              {trendingPlaces.map((place) => (
                <PlaceCard
                  key={place.id}
                  place={place}
                  categoryName={categoryMap[place.category_id]}
                  isFavorite={favoriteIds.has(place.id)}
                  isSaving={savingFavoriteId === place.id}
                  onToggleFavorite={handleToggleFavorite}
                />
              ))}
            </div>
          </div>
        </section>
      )}

      {/* Recently Added Section */}
      {!loading && !error && recentlyAdded.length > 0 && (
        <section className="section section--recent">
          <div className="section__container">
            <div className="section__header">
              <h2 className="section__title">Recently Added</h2>
              <p className="section__subtitle">Discover new destinations</p>
            </div>
            <div className="section__grid section__grid--recent">
              {recentlyAdded.map((place) => (
                <PlaceCard
                  key={place.id}
                  place={place}
                  categoryName={categoryMap[place.category_id]}
                  isFavorite={favoriteIds.has(place.id)}
                  isSaving={savingFavoriteId === place.id}
                  onToggleFavorite={handleToggleFavorite}
                />
              ))}
            </div>
          </div>
        </section>
      )}

      {/* All Places Section */}
      <main className="main" id="feed">
        {loading && (
          <LoadingSpinner size="lg" text="Loading places…" />
        )}

        {error && !loading && (
          <ErrorState
            title="Unable to load places"
            message={error}
            onRetry={retryLoad}
          />
        )}

        {!loading && !error && filteredPlaces.length === 0 && (
          <EmptyState
            icon={hasActiveFilters ? '🔍' : '🏞️'}
            title={hasActiveFilters ? 'No results found' : 'No places yet'}
            message={
              hasActiveFilters
                ? 'Try adjusting your search or filters to find what you\'re looking for.'
                : 'Check back soon as we add more amazing destinations across Zambia.'
            }
          >
            {hasActiveFilters && (
              <Button variant="gold" onClick={clearFilters}>
                Clear filters
              </Button>
            )}
          </EmptyState>
        )}

        {!loading && !error && filteredPlaces.length > 0 && (
          <>
            <div className="feed-meta">
              <p>
                Showing {visibleItems.length} of {filteredPlaces.length} places
                {isAuthenticated && favoriteIds.size > 0 && (
                  <span className="feed-meta__favorites">
                    {' '}
                    · {favoriteIds.size} saved
                  </span>
                )}
              </p>
              {hasActiveFilters && (
                <button type="button" className="feed-meta__clear" onClick={clearFilters}>
                  Clear filters
                </button>
              )}
            </div>

            <div className="feed">
              {visibleItems.map((place) => (
                <PlaceCard
                  key={place.id}
                  place={place}
                  categoryName={categoryMap[place.category_id]}
                  isFavorite={favoriteIds.has(place.id)}
                  isSaving={savingFavoriteId === place.id}
                  onToggleFavorite={handleToggleFavorite}
                />
              ))}
            </div>

            {hasMore && (
              <div ref={sentinelRef} className="feed-sentinel" aria-hidden="true">
                <LoadingSpinner size="sm" text="Loading more…" />
              </div>
            )}

            {!hasMore && filteredPlaces.length > 4 && (
              <p className="feed-end">You&apos;ve seen all places — explore again anytime.</p>
            )}
          </>
        )}
      </main>

      <footer className="footer">
        <p>© {new Date().getFullYear()} tÖury — Discover Zambia</p>
      </footer>
    </div>
  );
}

export default Home;
