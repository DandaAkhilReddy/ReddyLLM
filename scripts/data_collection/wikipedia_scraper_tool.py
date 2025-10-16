"""
Wikipedia Fitness Article Scraper Tool for MotleyCrew
Scrapes fitness-related articles from Wikipedia
"""

import json
import jsonlines
from pathlib import Path
from typing import List, Dict, Optional
import logging
import wikipediaapi
from langchain_core.tools import Tool

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WikipediaFitnessScraper:
    """Scrapes fitness domain articles from Wikipedia"""

    def __init__(self, output_dir: str = "data/raw/wikipedia"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Initialize Wikipedia API
        self.wiki = wikipediaapi.Wikipedia(
            user_agent='ReddyLLM/1.0 (fitness AI training data collection)',
            language='en',
            extract_format=wikipediaapi.ExtractFormat.WIKI
        )

        # Fitness-related Wikipedia categories and articles
        self.fitness_topics = [
            "Physical exercise",
            "Strength training",
            "Cardiovascular exercise",
            "Aerobic exercise",
            "Anaerobic exercise",
            "Weight training",
            "Bodybuilding",
            "Powerlifting",
            "Olympic weightlifting",
            "Calisthenics",
            "CrossFit",
            "High-intensity interval training",
            "Circuit training",
            "Plyometrics",
            "Stretching",
            "Flexibility",
            "Warm-up",
            "Cool-down",
            "Muscle",
            "Skeletal muscle",
            "Muscle contraction",
            "Muscle hypertrophy",
            "Muscle atrophy",
            "Exercise physiology",
            "Sports medicine",
            "Kinesiology",
            "Biomechanics",
            "Human anatomy",
            "Muscular system",
            "Cardiovascular system",
            "Respiratory system",
            "Metabolism",
            "Basal metabolic rate",
            "Energy system",
            "Adenosine triphosphate",
            "Glycolysis",
            "Krebs cycle",
            "Nutrition",
            "Protein",
            "Carbohydrate",
            "Fat",
            "Dietary supplement",
            "Sports nutrition",
            "Protein supplement",
            "Creatine",
            "Beta-Alanine",
            "Branched-chain amino acid",
            "Vitamins",
            "Minerals",
            "Hydration",
            "Dehydration",
            "Electrolyte",
            "Fitness",
            "Physical fitness",
            "Health",
            "Wellness",
            "Exercise",
            "Workout",
            "Training",
            "Progressive overload",
            "Periodization",
            "Recovery",
            "Overtraining",
            "Rest day",
            "Sleep",
            "Injury prevention",
            "Sports injury",
            "Delayed onset muscle soreness",
            "Tendinitis",
            "Sprain",
            "Strain",
        ]

    def scrape_article(self, title: str) -> Optional[Dict]:
        """Scrape a single Wikipedia article"""
        try:
            page = self.wiki.page(title)

            if not page.exists():
                logger.warning(f"Article '{title}' does not exist")
                return None

            # Extract text content
            text = page.text

            # Validate minimum length
            if len(text) < 100:
                logger.warning(f"Article '{title}' too short ({len(text)} chars)")
                return None

            # Create structured sample
            sample = {
                "text": text[:4000],  # Limit to 4000 chars for reasonable chunk size
                "source": f"wikipedia_{title.lower().replace(' ', '_')}",
                "category": self._categorize_article(title),
                "metadata": {
                    "title": title,
                    "url": page.fullurl,
                    "summary": page.summary[:500] if page.summary else "",
                }
            }

            return sample

        except Exception as e:
            logger.error(f"Error scraping '{title}': {e}")
            return None

    def _categorize_article(self, title: str) -> str:
        """Categorize article based on title keywords"""
        title_lower = title.lower()

        if any(word in title_lower for word in ["nutrition", "protein", "carbohydrate", "diet", "supplement"]):
            return "nutrition_fundamentals"
        elif any(word in title_lower for word in ["muscle", "anatomy", "physiology", "system"]):
            return "anatomy_physiology"
        elif any(word in title_lower for word in ["exercise", "training", "workout", "strength", "cardio"]):
            return "exercise_science"
        elif any(word in title_lower for word in ["injury", "medicine", "recovery", "soreness"]):
            return "sports_medicine"
        elif any(word in title_lower for word in ["metabolism", "energy", "biomechanics"]):
            return "training_methodology"
        else:
            return "exercise_science"

    def scrape_all_topics(self, max_articles: int = 100) -> List[Dict]:
        """Scrape multiple fitness topics"""
        logger.info(f"Starting Wikipedia scraping for {len(self.fitness_topics)} topics...")

        samples = []
        topics_to_scrape = self.fitness_topics[:max_articles]

        for i, topic in enumerate(topics_to_scrape, 1):
            logger.info(f"Scraping {i}/{len(topics_to_scrape)}: {topic}")

            sample = self.scrape_article(topic)
            if sample:
                samples.append(sample)

            # Be respectful to Wikipedia servers
            import time
            time.sleep(0.5)

        logger.info(f"Scraped {len(samples)} valid articles from Wikipedia")
        return samples

    def save_samples(self, samples: List[Dict], filename: str = "wikipedia_fitness.jsonl"):
        """Save samples to JSONL file"""
        output_path = self.output_dir / filename

        with jsonlines.open(output_path, mode='w') as writer:
            writer.write_all(samples)

        logger.info(f"Saved {len(samples)} samples to {output_path}")
        return str(output_path)


def scrape_wikipedia_fitness(max_articles: int = 100) -> str:
    """Main function callable by MotleyCrew agents"""
    scraper = WikipediaFitnessScraper()
    samples = scraper.scrape_all_topics(max_articles=max_articles)
    output_path = scraper.save_samples(samples)

    return f"Successfully scraped {len(samples)} Wikipedia fitness articles. Saved to: {output_path}"


# Create LangChain Tool for MotleyCrew
wikipedia_scraper_tool = Tool(
    name="wikipedia_fitness_scraper",
    func=lambda x: scrape_wikipedia_fitness(max_articles=int(x) if x else 100),
    description="Scrapes fitness-related articles from Wikipedia. Input: number of articles to scrape (default 100). Returns: path to saved JSONL file with scraped data."
)


if __name__ == "__main__":
    # Test the scraper
    print("Testing Wikipedia Fitness Scraper...")
    result = scrape_wikipedia_fitness(max_articles=10)
    print(result)
