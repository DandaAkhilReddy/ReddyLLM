"""
USDA Nutrition Database Scraper Tool for MotleyCrew
Scrapes nutrition information from USDA FoodData Central
"""

import json
import jsonlines
from pathlib import Path
from typing import List, Dict, Optional
import logging
import requests
import time
from langchain_core.tools import Tool

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class USDANutritionScraper:
    """Scrapes nutrition data from USDA FoodData Central"""

    def __init__(self, output_dir: str = "data/raw/usda", api_key: Optional[str] = None):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # USDA FoodData Central API
        self.base_url = "https://api.nal.usda.gov/fdc/v1"
        self.api_key = api_key or "DEMO_KEY"  # Replace with real API key

        # Common fitness-related food categories
        self.food_queries = [
            "chicken breast",
            "brown rice",
            "salmon",
            "eggs",
            "oatmeal",
            "sweet potato",
            "broccoli",
            "spinach",
            "almonds",
            "greek yogurt",
            "banana",
            "apple",
            "whey protein",
            "beef",
            "turkey",
            "quinoa",
            "avocado",
            "peanut butter",
            "milk",
            "tuna"
        ]

    def search_food(self, query: str, max_results: int = 10) -> List[Dict]:
        """Search USDA database for food items"""
        try:
            url = f"{self.base_url}/foods/search"
            params = {
                'query': query,
                'pageSize': max_results,
                'api_key': self.api_key
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            foods = data.get('foods', [])

            logger.info(f"Found {len(foods)} food items for query: {query}")
            return foods

        except Exception as e:
            logger.error(f"Error searching USDA for '{query}': {e}")
            return []

    def format_nutrition_info(self, food_item: Dict) -> Optional[Dict]:
        """Format food nutrition information"""
        try:
            description = food_item.get('description', 'Unknown food')

            # Extract key nutrients
            nutrients = food_item.get('foodNutrients', [])

            nutrition_text_parts = [
                f"Food: {description}",
                "\nNutrition Information (per 100g):"
            ]

            key_nutrients = {
                'Energy': 'kcal',
                'Protein': 'g',
                'Total lipid (fat)': 'g',
                'Carbohydrate, by difference': 'g',
                'Fiber, total dietary': 'g',
                'Sugars, total including NLEA': 'g'
            }

            for nutrient in nutrients:
                nutrient_name = nutrient.get('nutrientName', '')
                if nutrient_name in key_nutrients:
                    value = nutrient.get('value', 0)
                    unit = key_nutrients[nutrient_name]
                    nutrition_text_parts.append(f"- {nutrient_name}: {value}{unit}")

            nutrition_text = "\n".join(nutrition_text_parts)

            if len(nutrition_text) < 50:
                return None

            # Create structured sample
            sample = {
                "text": nutrition_text,
                "source": f"usda_{description.lower().replace(' ', '_')[:50]}",
                "category": "nutrition_fundamentals",
                "metadata": {
                    "food_name": description,
                    "fdc_id": food_item.get('fdcId'),
                    "food_category": food_item.get('foodCategory', '')
                }
            }

            return sample

        except Exception as e:
            logger.error(f"Error formatting nutrition info: {e}")
            return None

    def scrape_nutrition_data(self, max_per_query: int = 10) -> List[Dict]:
        """Scrape nutrition data for all food queries"""
        logger.info(f"Starting USDA nutrition scraping for {len(self.food_queries)} foods...")

        all_samples = []

        for query in self.food_queries:
            logger.info(f"Searching USDA for: {query}")

            # Search for food items
            foods = self.search_food(query, max_results=max_per_query)

            # Format each food item
            for i, food_item in enumerate(foods, 1):
                logger.info(f"Processing food {i}/{len(foods)}")

                sample = self.format_nutrition_info(food_item)
                if sample:
                    all_samples.append(sample)

            # Rate limiting
            time.sleep(0.5)

        logger.info(f"Scraped {len(all_samples)} nutrition samples from USDA")
        return all_samples

    def save_samples(self, samples: List[Dict], filename: str = "usda_nutrition.jsonl"):
        """Save samples to JSONL file"""
        output_path = self.output_dir / filename

        with jsonlines.open(output_path, mode='w') as writer:
            writer.write_all(samples)

        logger.info(f"Saved {len(samples)} samples to {output_path}")
        return str(output_path)


def scrape_usda_nutrition(max_per_query: int = 10) -> str:
    """Main function callable by MotleyCrew agents"""
    scraper = USDANutritionScraper()
    samples = scraper.scrape_nutrition_data(max_per_query=max_per_query)
    output_path = scraper.save_samples(samples)

    return f"Successfully scraped {len(samples)} USDA nutrition samples. Saved to: {output_path}"


# Create LangChain Tool for MotleyCrew
usda_scraper_tool = Tool(
    name="usda_nutrition_scraper",
    func=lambda x: scrape_usda_nutrition(max_per_query=int(x) if x else 10),
    description="Scrapes nutrition information from USDA FoodData Central. Input: max results per food item (default 10). Returns: path to saved JSONL file with nutrition data."
)


if __name__ == "__main__":
    # Test the scraper
    print("Testing USDA Nutrition Scraper...")
    result = scrape_usda_nutrition(max_per_query=3)
    print(result)
