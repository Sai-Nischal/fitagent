import { useState, useEffect } from 'react';
import { 
  ChefHat, 
  Search, 
  Sparkles, 
  BookOpen, 
  Plus, 
  Check, 
  RotateCcw, 
  Play, 
  UtensilsCrossed, 
  Info, 
  X,
  Flame,
  User,
  Clock
} from 'lucide-react';

function App() {
  // Application Modes: 'match' (by ingredients) or 'search' (direct search engine)
  const [mode, setMode] = useState('match');
  
  // Ingredients States
  const [categories, setCategories] = useState({});
  const [activeCategory, setActiveCategory] = useState('');
  const [selectedIngredients, setSelectedIngredients] = useState(new Set());
  
  // Recipe matching states
  const [matchedRecipes, setMatchedRecipes] = useState({ perfect: [], close: [] });
  const [matchingLoading, setMatchingLoading] = useState(false);

  // Search Engine states
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [searchLoading, setSearchLoading] = useState(false);
  const [hasSearched, setHasSearched] = useState(false);

  // Recipe detail modal state
  const [selectedRecipe, setSelectedRecipe] = useState(null);
  const [checkedIngredients, setCheckedIngredients] = useState(new Set());

  // Fetch categorized ingredients list from FastAPI on mount
  useEffect(() => {
    fetch('/api/ingredients')
      .then((res) => {
        if (!res.ok) throw new Error('Failed to fetch ingredients');
        return res.json();
      })
      .then((data) => {
        setCategories(data);
        const firstCategory = Object.keys(data)[0];
        if (firstCategory) setActiveCategory(firstCategory);
      })
      .catch((err) => console.error('Error fetching ingredients:', err));
  }, []);

  // Fetch recipe matches when selected ingredients change
  useEffect(() => {
    if (mode !== 'match') return;

    if (selectedIngredients.size === 0) {
      setMatchedRecipes({ perfect: [], close: [] });
      return;
    }

    setMatchingLoading(true);
    fetch('/api/match', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        selected_ingredients: Array.from(selectedIngredients)
      })
    })
      .then((res) => {
        if (!res.ok) throw new Error('Failed to match recipes');
        return res.json();
      })
      .then((data) => {
        setMatchedRecipes(data);
      })
      .catch((err) => console.error('Error matching recipes:', err))
      .finally(() => setMatchingLoading(false));
  }, [selectedIngredients, mode]);

  // Handle ingredient chip selection
  const toggleIngredient = (ingredient) => {
    const newSelected = new Set(selectedIngredients);
    if (newSelected.has(ingredient)) {
      newSelected.delete(ingredient);
    } else {
      newSelected.add(ingredient);
    }
    setSelectedIngredients(newSelected);
  };

  // Clear all selected ingredients
  const clearAllIngredients = () => {
    setSelectedIngredients(new Set());
    setMatchedRecipes({ perfect: [], close: [] });
  };

  // Direct search handler
  const handleSearchSubmit = (e) => {
    if (e) e.preventDefault();
    if (!searchQuery.trim()) return;

    setSearchLoading(true);
    setHasSearched(true);
    fetch(`/api/search?q=${encodeURIComponent(searchQuery)}`)
      .then((res) => {
        if (!res.ok) throw new Error('Search failed');
        return res.json();
      })
      .then((data) => {
        setSearchResults(data);
      })
      .catch((err) => console.error('Error searching recipes:', err))
      .finally(() => setSearchLoading(false));
  };

  // Reset search engine state
  const resetSearch = () => {
    setSearchQuery('');
    setSearchResults([]);
    setHasSearched(false);
  };

  // Open recipe details modal
  const openRecipeDetails = (recipe) => {
    setSelectedRecipe(recipe);
    setCheckedIngredients(new Set()); // Reset checked checklist for the new recipe
  };

  // Close modal
  const closeRecipeDetails = () => {
    setSelectedRecipe(null);
  };

  // Toggle checklist inside modal
  const toggleCheckedIngredient = (ingName) => {
    const newChecked = new Set(checkedIngredients);
    if (newChecked.has(ingName)) {
      newChecked.delete(ingName);
    } else {
      newChecked.add(ingName);
    }
    setCheckedIngredients(newChecked);
  };

  // Extract YouTube ID to get embeddable iframe URL
  const getYoutubeEmbedUrl = (url) => {
    if (!url) return null;
    const regExp = /^.*(youtu.be\/|v\/|u\/\w\/|embed\/|watch\?v=|\&v=)([^#\&\?]*).*/;
    const match = url.match(regExp);
    if (match && match[2].length === 11) {
      return `https://www.youtube.com/embed/${match[2]}`;
    }
    return null;
  };

  return (
    <div className="app-container">
      {/* Brand Header */}
      <header className="app-header">
        <h1 className="brand-title">
          <ChefHat size={44} /> Chef<span>Flow</span>
        </h1>
        <p className="brand-subtitle">
          Discover culinary masterpieces. Select what you have in your fridge to see what you can cook instantly, or search for any detailed recipe.
        </p>
      </header>

      {/* Mode Selector Toggle */}
      <div className="mode-toggle-bar">
        <button 
          className={`mode-btn ${mode === 'match' ? 'active' : ''}`}
          onClick={() => { setMode('match'); resetSearch(); }}
        >
          <Sparkles size={16} /> Find by Ingredients
        </button>
        <button 
          className={`mode-btn ${mode === 'search' ? 'active' : ''}`}
          onClick={() => { setMode('search'); clearAllIngredients(); }}
        >
          <Search size={16} /> Direct Search Engine
        </button>
      </div>

      {/* Dashboard Layout */}
      <main className="dashboard-grid">
        
        {/* Ingredient Selection Sidebar (Only active in 'match' mode) */}
        {mode === 'match' && (
          <aside className="sidebar-panel">
            <div className="panel-header">
              <h2 className="panel-title">
                <UtensilsCrossed size={18} /> Ingredients
              </h2>
              {selectedIngredients.size > 0 && (
                <button className="clear-btn" onClick={clearAllIngredients}>
                  <RotateCcw size={12} style={{ marginRight: '4px' }} /> Clear All
                </button>
              )}
            </div>

            {/* Categories tab selector */}
            <div className="category-menu">
              {Object.keys(categories).map((cat) => (
                <button
                  key={cat}
                  className={`category-tab ${activeCategory === cat ? 'active' : ''}`}
                  onClick={() => setActiveCategory(cat)}
                >
                  {cat}
                  <span className="count">
                    {categories[cat].filter(i => selectedIngredients.has(i)).length} / {categories[cat].length}
                  </span>
                </button>
              ))}
            </div>

            {/* Active Category Chips Grid */}
            {activeCategory && categories[activeCategory] && (
              <div className="ingredient-grid">
                {categories[activeCategory].map((ing) => {
                  const isSelected = selectedIngredients.has(ing);
                  return (
                    <button
                      key={ing}
                      className={`ingredient-chip ${isSelected ? 'selected' : ''}`}
                      onClick={() => toggleIngredient(ing)}
                    >
                      {isSelected && <Check size={12} />}
                      {ing}
                    </button>
                  );
                })}
              </div>
            )}
          </aside>
        )}

        {/* Search Input for Direct Search Mode */}
        {mode === 'search' && (
          <aside className="sidebar-panel">
            <h2 className="panel-title">
              <Search size={18} /> Recipe Search
            </h2>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-light-80)' }}>
              Type any dish or cuisine (e.g. Pasta, Biryani, Pancake, Indian) to query the global databases.
            </p>
            <form onSubmit={handleSearchSubmit} className="search-container" style={{ flexDirection: 'column' }}>
              <div className="search-input-wrapper">
                <Search size={18} />
                <input
                  type="text"
                  className="search-input"
                  placeholder="e.g. Spaghetti Carbonara..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                />
              </div>
              <button type="submit" className="search-btn" style={{ padding: '0.75rem', justifyContent: 'center' }}>
                Search Recipe
              </button>
            </form>
          </aside>
        )}

        {/* Right Panel: Display matched recipes or search results */}
        <section className="main-display">
          
          {/* A: MATCH INGREDIENTS MODE */}
          {mode === 'match' && (
            <div className="results-section">
              {/* Selected Ingredients count summary */}
              <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginBottom: '0.5rem' }}>
                {Array.from(selectedIngredients).map(ing => (
                  <span 
                    key={ing} 
                    className="ingredient-chip selected" 
                    style={{ fontSize: '0.75rem', padding: '0.25rem 0.6rem' }}
                    onClick={() => toggleIngredient(ing)}
                  >
                    {ing} <X size={10} style={{ marginLeft: '4px' }} />
                  </span>
                ))}
              </div>

              {selectedIngredients.size === 0 ? (
                <div className="empty-state">
                  <Sparkles size={48} />
                  <h3>No Ingredients Selected</h3>
                  <p>Choose the ingredients you have on the left panel to find matches.</p>
                </div>
              ) : matchingLoading ? (
                <div className="empty-state">
                  <ChefHat className="animate-spin" size={48} />
                  <h3>Finding recipes you can build...</h3>
                </div>
              ) : (
                <>
                  {/* Perfect Matches (100% matched) */}
                  {matchedRecipes.perfect.length > 0 && (
                    <div>
                      <h3 className="section-title" style={{ marginBottom: '1rem' }}>
                        Ready to Cook ({matchedRecipes.perfect.length})
                      </h3>
                      <div className="recipes-grid">
                        {matchedRecipes.perfect.map(recipe => (
                          <RecipeCard 
                            key={recipe.id} 
                            recipe={recipe} 
                            onClick={openRecipeDetails} 
                          />
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Close Matches (Missing 1-3 ingredients) */}
                  {matchedRecipes.close.length > 0 && (
                    <div style={{ marginTop: '1.5rem' }}>
                      <h3 className="section-title" style={{ marginBottom: '1rem' }}>
                        Missing a few ingredients ({matchedRecipes.close.length})
                      </h3>
                      <div className="recipes-grid">
                        {matchedRecipes.close.map(recipe => (
                          <RecipeCard 
                            key={recipe.id} 
                            recipe={recipe} 
                            onClick={openRecipeDetails} 
                          />
                        ))}
                      </div>
                    </div>
                  )}

                  {matchedRecipes.perfect.length === 0 && matchedRecipes.close.length === 0 && (
                    <div className="empty-state">
                      <UtensilsCrossed size={48} />
                      <h3>No Matches Found</h3>
                      <p>Try selecting more common pantry items or vegetables to unlock matching recipes.</p>
                    </div>
                  )}
                </>
              )}
            </div>
          )}

          {/* B: DIRECT SEARCH ENGINE MODE */}
          {mode === 'search' && (
            <div className="results-section">
              {!hasSearched ? (
                <div className="empty-state">
                  <Search size={48} />
                  <h3>Global Search Engine</h3>
                  <p>Search for any dish to get step-by-step preparation details, detailed checklists, and YouTube tutorial links.</p>
                </div>
              ) : searchLoading ? (
                <div className="empty-state">
                  <ChefHat size={48} />
                  <h3>Searching recipe databases...</h3>
                </div>
              ) : searchResults.length > 0 ? (
                <div>
                  <h3 className="section-title" style={{ marginBottom: '1rem' }}>
                    Search Results ({searchResults.length})
                  </h3>
                  <div className="recipes-grid">
                    {searchResults.map(recipe => (
                      <RecipeCard 
                        key={recipe.id} 
                        recipe={recipe} 
                        onClick={openRecipeDetails} 
                      />
                    ))}
                  </div>
                </div>
              ) : (
                <div className="empty-state">
                  <Info size={48} />
                  <h3>No Results Found</h3>
                  <p>We couldn't find any recipes matching "{searchQuery}". Check the spelling or try another query.</p>
                </div>
              )}
            </div>
          )}

        </section>
      </main>

      {/* Recipe Detail Overlay Modal */}
      {selectedRecipe && (
        <div className="modal-overlay" onClick={closeRecipeDetails}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            
            {/* Modal Header (Image & Overlay gradient) */}
            <div className="modal-header">
              <img 
                className="modal-header-image" 
                src={selectedRecipe.image} 
                alt={selectedRecipe.name} 
              />
              <div className="modal-header-gradient"></div>
              <button className="modal-close-btn" onClick={closeRecipeDetails}>
                <X size={20} />
              </button>
            </div>

            {/* Modal Scrollable Body */}
            <div className="modal-body">
              
              {/* Title and Youtube Link Row */}
              <div className="modal-title-row">
                <div>
                  <span style={{ fontSize: '0.8rem', fontWeight: '800', textTransform: 'uppercase', color: 'var(--accent-bright)', letterSpacing: '0.05em' }}>
                    {selectedRecipe.category}
                  </span>
                  <h2 className="modal-title">{selectedRecipe.name}</h2>
                </div>

                {selectedRecipe.youtube && (
                  <a 
                    className="modal-yt-btn" 
                    href={selectedRecipe.youtube} 
                    target="_blank" 
                    rel="noopener noreferrer"
                  >
                    <Play size={16} fill="currentColor" /> Watch on YouTube
                  </a>
                )}
              </div>

              {/* Description */}
              <p style={{ color: 'var(--text-light-80)', fontStyle: 'italic' }}>
                "{selectedRecipe.description}"
              </p>

              {/* Recipe Meta Info Grid */}
              <div className="modal-info-bar">
                <div className="info-item">
                  <span className="info-label">Prep Time</span>
                  <span className="info-value">{selectedRecipe.prepTime || '15 mins'}</span>
                </div>
                <div className="info-item">
                  <span className="info-label">Cook Time</span>
                  <span className="info-value">{selectedRecipe.cookTime || '20 mins'}</span>
                </div>
                <div className="info-item">
                  <span className="info-label">Servings</span>
                  <span className="info-value">{selectedRecipe.servings || 4} servings</span>
                </div>
                <div className="info-item">
                  <span className="info-label">Difficulty</span>
                  <span className="info-value">{selectedRecipe.difficulty || 'Medium'}</span>
                </div>
              </div>

              {/* YouTube Video Player Embed Section */}
              {getYoutubeEmbedUrl(selectedRecipe.youtube) && (
                <div style={{ marginTop: '0.5rem', borderRadius: '12px', overflow: 'hidden', border: '1px solid var(--text-light-20)' }}>
                  <iframe
                    width="100%"
                    height="350"
                    src={getYoutubeEmbedUrl(selectedRecipe.youtube)}
                    title={`${selectedRecipe.name} Video Tutorial`}
                    frameBorder="0"
                    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
                    allowFullScreen
                  ></iframe>
                </div>
              )}

              {/* Ingredients Checklist */}
              <div>
                <h4 className="modal-section-title">Ingredients Checklist</h4>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-light-50)', marginBottom: '0.75rem' }}>
                  Tap ingredients as you gather them to cross them off:
                </p>
                <div className="modal-ingredients-list">
                  {selectedRecipe.ingredients.map((ing, idx) => {
                    const uniqueKey = `${ing.name}-${idx}`;
                    const isChecked = checkedIngredients.has(uniqueKey);
                    return (
                      <label key={uniqueKey} className="ingredient-checkbox-label">
                        <input 
                          type="checkbox" 
                          checked={isChecked}
                          onChange={() => toggleCheckedIngredient(uniqueKey)}
                        />
                        <span>{ing.amount} {ing.name}</span>
                      </label>
                    );
                  })}
                </div>
              </div>

              {/* Cooking Instructions Step-by-Step */}
              <div>
                <h4 className="modal-section-title">Step-by-Step Directions</h4>
                <div className="instructions-list">
                  {selectedRecipe.instructions.map((step, idx) => (
                    <div key={idx} className="instruction-step">
                      <div className="step-number">{idx + 1}</div>
                      <div className="step-text">{step}</div>
                    </div>
                  ))}
                </div>
              </div>

            </div>
          </div>
        </div>
      )}
    </div>
  );
}

// Sub-component for Recipe Cards in grids
function RecipeCard({ recipe, onClick }) {
  const isPerfect = recipe.missing_ingredients && recipe.missing_ingredients.length === 0;
  
  return (
    <div className="recipe-card" onClick={() => onClick(recipe)}>
      <img className="recipe-card-image" src={recipe.image} alt={recipe.name} />
      <div className="recipe-card-content">
        <div className="recipe-card-meta">
          <span>{recipe.category || 'General'}</span>
          <span>{recipe.cookTime || '20m'}</span>
        </div>
        <h3 className="recipe-card-title">{recipe.name}</h3>
        <p className="recipe-card-desc">{recipe.description}</p>
        
        {/* Footers for match metrics */}
        <div className="recipe-card-footer">
          {recipe.match_percentage !== undefined && (
            <span className={`match-badge ${isPerfect ? 'perfect' : 'close'}`}>
              {isPerfect ? 'Ready to Cook (100%)' : `${recipe.match_percentage}% Match`}
            </span>
          )}
          {recipe.source === 'api' && (
            <span className="match-badge source">Global Search</span>
          )}
          {recipe.missing_ingredients && recipe.missing_ingredients.length > 0 && (
            <div className="missing-tags">
              Missing: {recipe.missing_ingredients.join(', ')}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
