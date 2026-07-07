import urllib.request
import urllib.parse
import json
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any

app = FastAPI(title="Recipe Finder API")

# Configure CORS so our React frontend can access this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For local development, allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ingredient database categories
INGREDIENTS_DB = {
    "Vegetables": [
        "Tomato", "Onion", "Garlic", "Potato", "Spinach", 
        "Carrot", "Bell Pepper", "Broccoli", "Ginger", "Chili", "Lemon"
    ],
    "Proteins": [
        "Chicken", "Beef", "Pork", "Egg", "Tofu", 
        "Shrimp", "Chickpeas", "Paneer", "Salmon", "Beans"
    ],
    "Grains & Bakery": [
        "Rice", "Pasta", "Bread", "Flour", "Oats", "Tortilla"
    ],
    "Dairy & Alternatives": [
        "Milk", "Cheese", "Butter", "Yogurt", "Cream", "Coconut Milk"
    ],
    "Pantry & Spices": [
        "Olive Oil", "Soy Sauce", "Curry Powder", "Cumin", 
        "Oregano", "Sugar", "Salt", "Black Pepper", "Tomato Paste"
    ]
}

# Curated local database of detailed recipes
LOCAL_RECIPES = [
    {
        "id": "local_1",
        "name": "Classic Pasta Pomodoro",
        "description": "A simple and delicious Italian pasta dish with a rich tomato sauce, garlic, and cheese.",
        "image": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?w=600&auto=format&fit=crop",
        "prepTime": "10 mins",
        "cookTime": "15 mins",
        "servings": 2,
        "difficulty": "Easy",
        "youtube": "https://www.youtube.com/watch?v=13zEEiYhDqY",
        "category": "Italian",
        "ingredients": [
            {"name": "Pasta", "amount": "200g"},
            {"name": "Tomato", "amount": "4 large, chopped"},
            {"name": "Garlic", "amount": "3 cloves, minced"},
            {"name": "Olive Oil", "amount": "2 tbsp"},
            {"name": "Cheese", "amount": "50g, grated"},
            {"name": "Salt", "amount": "1 tsp"},
            {"name": "Black Pepper", "amount": "1/2 tsp"}
        ],
        "instructions": [
            "Boil water in a large pot, add salt, and cook the pasta according to package instructions until al dente.",
            "While pasta cooks, heat olive oil in a pan over medium heat. Add minced garlic and sauté for 1-2 minutes until fragrant.",
            "Add the chopped tomatoes to the pan. Cook for 8-10 minutes, breaking them down with a spoon to form a sauce. Season with salt and black pepper.",
            "Drain the pasta and toss it directly into the tomato sauce. Mix well.",
            "Serve hot, topped with grated cheese."
        ]
    },
    {
        "id": "local_2",
        "name": "Fragrant Chicken Curry",
        "description": "A classic Indian style chicken curry cooked with onion, ginger, garlic, and coconut milk.",
        "image": "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=600&auto=format&fit=crop",
        "prepTime": "15 mins",
        "cookTime": "25 mins",
        "servings": 4,
        "difficulty": "Medium",
        "youtube": "https://www.youtube.com/watch?v=apLA8408b0Y",
        "category": "Indian",
        "ingredients": [
            {"name": "Chicken", "amount": "500g, cubed"},
            {"name": "Onion", "amount": "1 large, chopped"},
            {"name": "Garlic", "amount": "4 cloves, minced"},
            {"name": "Ginger", "amount": "1 inch, grated"},
            {"name": "Tomato", "amount": "2 medium, pureed"},
            {"name": "Curry Powder", "amount": "2 tbsp"},
            {"name": "Coconut Milk", "amount": "400ml"},
            {"name": "Olive Oil", "amount": "2 tbsp"},
            {"name": "Salt", "amount": "1 tsp"}
        ],
        "instructions": [
            "Heat oil in a deep pot over medium-high heat. Add chopped onions and cook until soft and golden brown.",
            "Add minced garlic, ginger, and curry powder. Stir constantly for 1 minute to cook the spices.",
            "Add the chicken cubes and cook for 5-6 minutes until browned on the outside.",
            "Pour in the pureed tomatoes and cook for 3 minutes, then add coconut milk and salt. Bring to a simmer.",
            "Lower the heat, cover, and let it simmer for 15 minutes until the chicken is tender and cooked through. Serve with rice."
        ]
    },
    {
        "id": "local_3",
        "name": "Paneer Butter Masala",
        "description": "A rich, creamy North Indian dish made with soft paneer cubes in a buttery tomato-onion sauce.",
        "image": "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=600&auto=format&fit=crop",
        "prepTime": "15 mins",
        "cookTime": "20 mins",
        "servings": 3,
        "difficulty": "Medium",
        "youtube": "https://www.youtube.com/watch?v=k3tF9WbB17U",
        "category": "Indian",
        "ingredients": [
            {"name": "Paneer", "amount": "250g, cubed"},
            {"name": "Butter", "amount": "3 tbsp"},
            {"name": "Onion", "amount": "1 large, pureed"},
            {"name": "Tomato", "amount": "3 medium, pureed"},
            {"name": "Garlic", "amount": "4 cloves, minced"},
            {"name": "Ginger", "amount": "1 inch, grated"},
            {"name": "Cream", "amount": "3 tbsp"},
            {"name": "Cumin", "amount": "1 tsp"},
            {"name": "Salt", "amount": "1 tsp"}
        ],
        "instructions": [
            "Melt 2 tbsp of butter in a pan. Add the cumin seeds and let them sizzle.",
            "Add the onion puree and sauté for 5 minutes until the raw smell disappears.",
            "Add the ginger, garlic, and salt, then pour in the tomato puree. Cook for 6-8 minutes until oil starts separating from the sauce.",
            "Stir in the paneer cubes and let them simmer in the gravy for 5 minutes.",
            "Add the remaining 1 tbsp of butter and heavy cream. Mix well, cook for 1 more minute, and serve hot."
        ]
    },
    {
        "id": "local_4",
        "name": "Garlic Butter Shrimp",
        "description": "Succulent shrimp sautéed in a rich garlic butter sauce, finished with fresh lemon juice.",
        "image": "https://images.unsplash.com/photo-1559742811-82410b510404?w=600&auto=format&fit=crop",
        "prepTime": "5 mins",
        "cookTime": "7 mins",
        "servings": 2,
        "difficulty": "Easy",
        "youtube": "https://www.youtube.com/watch?v=p4vW7B4jX4s",
        "category": "Seafood",
        "ingredients": [
            {"name": "Shrimp", "amount": "300g, peeled and deveined"},
            {"name": "Butter", "amount": "3 tbsp"},
            {"name": "Garlic", "amount": "5 cloves, minced"},
            {"name": "Lemon", "amount": "1/2 juice"},
            {"name": "Olive Oil", "amount": "1 tbsp"},
            {"name": "Salt", "amount": "1/2 tsp"},
            {"name": "Black Pepper", "amount": "1/2 tsp"}
        ],
        "instructions": [
            "Pat the shrimp dry and season with salt and black pepper.",
            "Heat olive oil and 1 tbsp of butter in a large skillet over medium-high heat. Add the shrimp in a single layer and cook for 2 minutes on one side.",
            "Flip the shrimp, add the remaining 2 tbsp of butter and minced garlic. Sauté for 1-2 minutes until garlic is fragrant and shrimp is pink and opaque.",
            "Squeeze the fresh lemon juice over the top. Stir everything to combine and serve immediately."
        ]
    },
    {
        "id": "local_5",
        "name": "Potato & Spinach Hash",
        "description": "A comforting breakfast or side dish made of crispy pan-fried potatoes, fresh spinach, and eggs.",
        "image": "https://images.unsplash.com/photo-1584269600464-37b1b58a9fe7?w=600&auto=format&fit=crop",
        "prepTime": "10 mins",
        "cookTime": "15 mins",
        "servings": 2,
        "difficulty": "Easy",
        "youtube": "https://www.youtube.com/watch?v=F3QYc4qU13U",
        "category": "Breakfast",
        "ingredients": [
            {"name": "Potato", "amount": "2 large, diced"},
            {"name": "Spinach", "amount": "2 cups, packed"},
            {"name": "Onion", "amount": "1/2 chopped"},
            {"name": "Garlic", "amount": "2 cloves, minced"},
            {"name": "Olive Oil", "amount": "2 tbsp"},
            {"name": "Egg", "amount": "2 large"},
            {"name": "Salt", "amount": "1/2 tsp"},
            {"name": "Black Pepper", "amount": "1/4 tsp"}
        ],
        "instructions": [
            "Boil the diced potatoes in salted water for 5 minutes until slightly tender, then drain.",
            "Heat olive oil in a skillet. Add the diced potatoes and cook for 8-10 minutes, stirring occasionally, until crispy and golden brown.",
            "Add onions and garlic to the skillet. Cook for 2-3 minutes until soft.",
            "Stir in the spinach and cook until wilted. Season with salt and black pepper.",
            "Make two small wells in the mixture, crack an egg into each well, cover the skillet, and cook for 3-4 minutes until the egg whites are set but yolks are still runny."
        ]
    },
    {
        "id": "local_6",
        "name": "Garlic Tofu & Broccoli Stir Fry",
        "description": "Healthy vegan dish made of crispy tofu cubes and fresh broccoli in a savory ginger-soy sauce.",
        "image": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=600&auto=format&fit=crop",
        "prepTime": "10 mins",
        "cookTime": "10 mins",
        "servings": 2,
        "difficulty": "Easy",
        "youtube": "https://www.youtube.com/watch?v=VlI4w8p1Dpg",
        "category": "Vegan",
        "ingredients": [
            {"name": "Tofu", "amount": "200g, cubed"},
            {"name": "Broccoli", "amount": "1 head, cut into florets"},
            {"name": "Garlic", "amount": "3 cloves, minced"},
            {"name": "Ginger", "amount": "1 tsp, grated"},
            {"name": "Soy Sauce", "amount": "2 tbsp"},
            {"name": "Olive Oil", "amount": "2 tbsp"},
            {"name": "Onion", "amount": "1/2 chopped"},
            {"name": "Sugar", "amount": "1 tsp"}
        ],
        "instructions": [
            "Press the tofu block to remove excess water, then cut into bite-size cubes.",
            "Heat 1 tbsp olive oil in a pan over medium-high heat. Add tofu cubes and fry for 5-6 minutes, turning occasionally, until crispy and golden. Remove from pan and set aside.",
            "Add remaining 1 tbsp olive oil to the pan. Add minced garlic, ginger, and onions. Sauté for 1 minute.",
            "Add broccoli florets and 2 tbsp of water. Cover and steam for 3 minutes until broccoli is vibrant green and slightly tender.",
            "Return tofu to the pan. Pour in the soy sauce and sugar. Toss everything together for 1-2 minutes until well coated and hot. Serve with rice."
        ]
    },
    {
        "id": "local_7",
        "name": "Fluffy Cheese Omelette",
        "description": "The ultimate comfort breakfast: a simple fluffy egg omelette filled with melted cheese.",
        "image": "https://images.unsplash.com/photo-1594911774802-8822a707caff?w=600&auto=format&fit=crop",
        "prepTime": "5 mins",
        "cookTime": "5 mins",
        "servings": 1,
        "difficulty": "Easy",
        "youtube": "https://www.youtube.com/watch?v=Nn11D2V7-4s",
        "category": "Breakfast",
        "ingredients": [
            {"name": "Egg", "amount": "2 large"},
            {"name": "Cheese", "amount": "50g, grated"},
            {"name": "Butter", "amount": "1 tbsp"},
            {"name": "Milk", "amount": "1 tbsp"},
            {"name": "Salt", "amount": "1/4 tsp"},
            {"name": "Black Pepper", "amount": "1/8 tsp"}
        ],
        "instructions": [
            "In a bowl, whisk the eggs, milk, salt, and black pepper together until light and frothy.",
            "Melt butter in a non-stick skillet over medium-low heat. Pour in the egg mixture.",
            "As the eggs begin to set around the edges, gently push them toward the center with a spatula, letting the uncooked eggs run underneath.",
            "When the surface is mostly set but still slightly wet, sprinkle grated cheese over one half of the omelette.",
            "Fold the omelette in half over the cheese. Cook for another 30 seconds until cheese is melted, then slide onto a plate."
        ]
    },
    {
        "id": "local_8",
        "name": "Hearty Chickpea & Tomato Stew",
        "description": "A comforting vegan stew packed with protein-rich chickpeas, tomatoes, garlic, and aromatic cumin.",
        "image": "https://images.unsplash.com/photo-1547592180-85f173990554?w=600&auto=format&fit=crop",
        "prepTime": "10 mins",
        "cookTime": "20 mins",
        "servings": 3,
        "difficulty": "Easy",
        "youtube": "https://www.youtube.com/watch?v=WzFv9tI2_o8",
        "category": "Vegan",
        "ingredients": [
            {"name": "Chickpeas", "amount": "400g, canned or boiled"},
            {"name": "Tomato", "amount": "1 can (400g) or 3 chopped fresh"},
            {"name": "Onion", "amount": "1 medium, chopped"},
            {"name": "Garlic", "amount": "3 cloves, minced"},
            {"name": "Olive Oil", "amount": "2 tbsp"},
            {"name": "Cumin", "amount": "1 tsp"},
            {"name": "Oregano", "amount": "1 tsp"},
            {"name": "Salt", "amount": "1 tsp"}
        ],
        "instructions": [
            "Heat olive oil in a saucepan over medium heat. Sauté onions and garlic for 3 minutes until soft.",
            "Add the cumin and oregano, stirring for 30 seconds to toast the spices.",
            "Pour in the tomatoes (with their juices) and add salt. Cook for 5 minutes, breaking the tomatoes down.",
            "Stir in the drained chickpeas. Bring to a boil, then reduce heat and let it simmer for 12-15 minutes until the sauce thickens.",
            "Mash a few chickpeas against the side of the pot to make the stew extra creamy. Serve warm with bread."
        ]
    },
    {
        "id": "local_9",
        "name": "Chicken Quesadilla",
        "description": "Crispy toasted tortillas stuffed with juicy chicken, melted cheese, and bell peppers.",
        "image": "https://images.unsplash.com/photo-1599974579688-8dbdd335c77f?w=600&auto=format&fit=crop",
        "prepTime": "10 mins",
        "cookTime": "10 mins",
        "servings": 2,
        "difficulty": "Easy",
        "youtube": "https://www.youtube.com/watch?v=H74tN7e5Uq0",
        "category": "Mexican",
        "ingredients": [
            {"name": "Chicken", "amount": "200g, cooked and shredded"},
            {"name": "Tortilla", "amount": "2 large"},
            {"name": "Cheese", "amount": "100g, shredded"},
            {"name": "Bell Pepper", "amount": "1/2 chopped"},
            {"name": "Onion", "amount": "1/2 chopped"},
            {"name": "Olive Oil", "amount": "1 tbsp"}
        ],
        "instructions": [
            "Heat 1/2 tbsp of olive oil in a pan and sauté the chopped onions and bell peppers for 3-4 minutes until softened. Remove and set aside.",
            "Place one tortilla in a dry skillet over medium heat. Sprinkle half the cheese, then add the shredded chicken and sautéed veggies.",
            "Top with the remaining cheese and place the second tortilla on top.",
            "Brush the top tortilla with a little olive oil, and cook for 3-4 minutes until the bottom tortilla is golden brown and crispy.",
            "Carefully flip and cook the other side for another 3 minutes until cheese is fully melted. Cut into quarters and serve."
        ]
    },
    {
        "id": "local_10",
        "name": "Easy Egg Fried Rice",
        "description": "Fast and flavorful fried rice tossed with eggs, onions, garlic, and soy sauce.",
        "image": "https://images.unsplash.com/photo-1512058564366-18510be2db19?w=600&auto=format&fit=crop",
        "prepTime": "5 mins",
        "cookTime": "8 mins",
        "servings": 2,
        "difficulty": "Easy",
        "youtube": "https://www.youtube.com/watch?v=qR2P1V5-C44",
        "category": "Asian",
        "ingredients": [
            {"name": "Egg", "amount": "2 large"},
            {"name": "Rice", "amount": "2 cups, cooked and chilled"},
            {"name": "Onion", "amount": "1/2 chopped"},
            {"name": "Garlic", "amount": "2 cloves, minced"},
            {"name": "Soy Sauce", "amount": "1.5 tbsp"},
            {"name": "Butter", "amount": "1 tbsp"},
            {"name": "Salt", "amount": "1/4 tsp"},
            {"name": "Black Pepper", "amount": "1/4 tsp"}
        ],
        "instructions": [
            "Beat eggs in a small bowl with salt and pepper.",
            "Melt butter in a large skillet or wok over medium-high heat. Add the onions and garlic, and sauté for 2 minutes.",
            "Push the onions/garlic to the side of the pan. Pour the beaten eggs into the empty space. Scramble the eggs until mostly cooked.",
            "Add the cold cooked rice to the pan. Break up any clumps with a spatula.",
            "Drizzle the soy sauce over the rice. Stir-fry everything together rapidly on high heat for 3 minutes until rice is hot and coated. Serve immediately."
        ]
    }
]

class MatchRequest(BaseModel):
    selected_ingredients: List[str]

@app.get("/api/ingredients")
def get_ingredients():
    """Return categorized list of selectable ingredients."""
    return INGREDIENTS_DB

@app.post("/api/match")
def match_recipes(req: MatchRequest):
    """Match selected ingredients against local recipe database."""
    user_ingredients = {i.lower().strip() for i in req.selected_ingredients}
    
    perfect_matches = []
    close_matches = []
    
    for r in LOCAL_RECIPES:
        # Determine recipe core ingredients (ignoring condiments like salt/pepper/water if we want,
        # but let's compare whatever is in the list)
        recipe_ing_names = [ing["name"].lower().strip() for ing in r["ingredients"]]
        
        # Calculate intersection
        matched = []
        missing = []
        
        for ing in r["ingredients"]:
            ing_name = ing["name"].lower().strip()
            # Try exact match or substring match
            found = False
            for user_ing in user_ingredients:
                if user_ing in ing_name or ing_name in user_ing:
                    found = True
                    break
            
            if found:
                matched.append(ing["name"])
            else:
                # Basic kitchen items like Salt and Pepper can be auto-matched if the user forgot them
                if ing_name in ["salt", "black pepper", "water"]:
                    matched.append(ing["name"])
                else:
                    missing.append(ing["name"])
                    
        total_required = len(r["ingredients"])
        match_count = len(matched)
        percent = int((match_count / total_required) * 100) if total_required > 0 else 0
        
        recipe_data = {
            **r,
            "matched_ingredients": matched,
            "missing_ingredients": missing,
            "match_percentage": percent
        }
        
        if len(missing) == 0:
            perfect_matches.append(recipe_data)
        elif len(missing) <= 3:
            close_matches.append(recipe_data)
            
    # Sort matches by percentage descending
    perfect_matches.sort(key=lambda x: x["match_percentage"], reverse=True)
    close_matches.sort(key=lambda x: x["match_percentage"], reverse=True)
    
    return {
        "perfect": perfect_matches,
        "close": close_matches
    }

@app.get("/api/search")
def search_recipes(q: str = Query(..., description="Query term to search")):
    """
    Search engine that queries the local database and queries TheMealDB API
    to return recipes with preparation instructions, images, and YouTube links.
    """
    q_lower = q.lower().strip()
    results = []
    
    # 1. Search Local DB
    for r in LOCAL_RECIPES:
        if q_lower in r["name"].lower() or q_lower in r["description"].lower() or q_lower in r["category"].lower():
            results.append({
                **r,
                "source": "local"
            })
            
    # 2. Query TheMealDB API
    mealdb_url = f"https://www.themealdb.com/api/json/v1/1/search.php?s={urllib.parse.quote(q)}"
    try:
        req = urllib.request.Request(
            mealdb_url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode())
            meals = data.get("meals")
            if meals:
                for meal in meals:
                    # Avoid duplicates if the local db happens to match
                    if any(meal["strMeal"].lower().strip() == r["name"].lower().strip() for r in results):
                        continue
                    
                    # Parse ingredients
                    ingredients = []
                    for i in range(1, 21):
                        ing_name = meal.get(f"strIngredient{i}")
                        ing_meas = meal.get(f"strMeasure{i}")
                        if ing_name and ing_name.strip():
                            ingredients.append({
                                "name": ing_name.strip().title(),
                                "amount": ing_meas.strip() if ing_meas else "to taste"
                            })
                            
                    # Parse instructions
                    raw_inst = meal.get("strInstructions") or ""
                    # Split instructions by newlines and filter empty lines
                    inst_lines = [
                        line.strip() 
                        for line in raw_inst.split("\r\n") 
                        if line.strip() and not line.strip().isdigit()
                    ]
                    # If split by newlines didn't work well, split by period
                    if len(inst_lines) <= 1:
                        inst_lines = [
                            s.strip() + "." 
                            for s in raw_inst.split(".") 
                            if s.strip()
                        ]
                    
                    results.append({
                        "id": f"mealdb_{meal['idMeal']}",
                        "name": meal["strMeal"],
                        "description": f"A traditional {meal.get('strArea', '')} {meal.get('strCategory', '')} dish.",
                        "image": meal["strMealThumb"],
                        "prepTime": "15 mins",
                        "cookTime": "20 mins",
                        "servings": 4,
                        "difficulty": "Medium",
                        "youtube": meal.get("strYoutube") or f"https://www.youtube.com/results?search_query={urllib.parse.quote(meal['strMeal'] + ' recipe')}",
                        "category": meal.get("strCategory", "General"),
                        "ingredients": ingredients,
                        "instructions": inst_lines,
                        "source": "api"
                    })
    except Exception as e:
        print(f"Error querying TheMealDB API: {e}")
        # Fail silently and return local matches only if API is down or no network
        pass
        
    return results
