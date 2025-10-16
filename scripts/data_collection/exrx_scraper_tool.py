"""
ExRx Exercise Database Scraper Tool for MotleyCrew
Scrapes exercise descriptions, techniques, and muscle information from ExRx.net
"""

import json
import jsonlines
from pathlib import Path
from typing import List, Dict, Optional
import logging
import requests
from bs4 import BeautifulSoup
import time
from langchain_core.tools import Tool

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ExRxExerciseScraper:
    """Scrapes exercise database from ExRx.net"""

    def __init__(self, output_dir: str = "data/raw/exrx"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.base_url = "https://exrx.net"

        # Exercise directory pages to scrape
        self.exercise_pages = [
            "/Lists/ExList/ChestWt",  # Chest exercises
            "/Lists/ExList/BackWt",  # Back exercises
            "/Lists/ExList/ShouldWt",  # Shoulder exercises
            "/Lists/ExList/ArmWt",  # Arm exercises
            "/Lists/ExList/ThighWt",  # Thigh exercises
            "/Lists/ExList/CalfWt",  # Calf exercises
            "/Lists/ExList/AbdomWt",  # Abdominal exercises
            "/Lists/ExList/HipsWt",  # Hip exercises
            "/Lists/ExList/NeckWt",  # Neck exercises
        ]

        self.headers = {
            'User-Agent': 'ReddyLLM/1.0 (fitness AI training data collection; educational use)'
        }

    def scrape_exercise_list_page(self, page_path: str) -> List[str]:
        """Scrape exercise links from a list page"""
        try:
            url = f"{self.base_url}{page_path}"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Find all exercise links
            exercise_links = []
            for link in soup.find_all('a'):
                href = link.get('href', '')
                if '/WeightExercises/' in href and href not in exercise_links:
                    exercise_links.append(href)

            logger.info(f"Found {len(exercise_links)} exercises in {page_path}")
            return exercise_links

        except Exception as e:
            logger.error(f"Error scraping {page_path}: {e}")
            return []

    def scrape_exercise_page(self, exercise_path: str) -> Optional[Dict]:
        """Scrape individual exercise page"""
        try:
            url = f"{self.base_url}{exercise_path}"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract exercise name from title or h1
            title = soup.find('title')
            exercise_name = title.text.strip() if title else "Unknown Exercise"

            # Extract main content
            content_parts = []

            # Get all paragraphs and list items
            for elem in soup.find_all(['p', 'li', 'h2', 'h3']):
                text = elem.get_text(strip=True)
                if text and len(text) > 10:
                    content_parts.append(text)

            text_content = "\n\n".join(content_parts)

            if len(text_content) < 50:
                logger.warning(f"Exercise '{exercise_name}' has insufficient content")
                return None

            # Extract muscle information
            muscle_info = self._extract_muscle_info(soup)

            # Create structured sample
            sample = {
                "text": f"Exercise: {exercise_name}\n\n{text_content[:2000]}",
                "source": f"exrx_{exercise_name.lower().replace(' ', '_')}",
                "category": "exercise_science",
                "metadata": {
                    "exercise_name": exercise_name,
                    "url": url,
                    "muscles": muscle_info,
                    "equipment": self._extract_equipment(soup),
                }
            }

            return sample

        except Exception as e:
            logger.error(f"Error scraping exercise {exercise_path}: {e}")
            return None

    def _extract_muscle_info(self, soup: BeautifulSoup) -> Dict:
        """Extract target muscles and synergists"""
        muscles = {"target": [], "synergists": []}

        # Look for muscle information in tables or lists
        for text in soup.stripped_strings:
            if "Target" in text or "Prime Mover" in text:
                muscles["target"].append(text)
            elif "Synergist" in text or "Secondary" in text:
                muscles["synergists"].append(text)

        return muscles

    def _extract_equipment(self, soup: BeautifulSoup) -> str:
        """Extract equipment needed"""
        # Look for equipment mentions
        equipment_keywords = ["barbell", "dumbbell", "cable", "machine", "bodyweight", "kettlebell"]

        for keyword in equipment_keywords:
            if keyword in soup.get_text().lower():
                return keyword.title()

        return "Unknown"

    def scrape_all_exercises(self, max_per_category: int = 20) -> List[Dict]:
        """Scrape exercises from all categories"""
        logger.info(f"Starting ExRx exercise scraping...")

        all_samples = []

        for page_path in self.exercise_pages:
            logger.info(f"Processing category: {page_path}")

            # Get exercise links
            exercise_links = self.scrape_exercise_list_page(page_path)

            # Limit per category
            exercise_links = exercise_links[:max_per_category]

            # Scrape each exercise
            for i, exercise_link in enumerate(exercise_links, 1):
                logger.info(f"Scraping exercise {i}/{len(exercise_links)}: {exercise_link}")

                sample = self.scrape_exercise_page(exercise_link)
                if sample:
                    all_samples.append(sample)

                # Be respectful - rate limit
                time.sleep(1)

            # Delay between categories
            time.sleep(2)

        logger.info(f"Scraped {len(all_samples)} exercises from ExRx")
        return all_samples

    def save_samples(self, samples: List[Dict], filename: str = "exrx_exercises.jsonl"):
        """Save samples to JSONL file"""
        output_path = self.output_dir / filename

        with jsonlines.open(output_path, mode='w') as writer:
            writer.write_all(samples)

        logger.info(f"Saved {len(samples)} samples to {output_path}")
        return str(output_path)


def scrape_exrx_exercises(max_per_category: int = 20) -> str:
    """Main function callable by MotleyCrew agents"""
    scraper = ExRxExerciseScraper()
    samples = scraper.scrape_all_exercises(max_per_category=max_per_category)
    output_path = scraper.save_samples(samples)

    return f"Successfully scraped {len(samples)} ExRx exercises. Saved to: {output_path}"


# Create LangChain Tool for MotleyCrew
exrx_scraper_tool = Tool(
    name="exrx_exercise_scraper",
    func=lambda x: scrape_exrx_exercises(max_per_category=int(x) if x else 20),
    description="Scrapes exercise descriptions and techniques from ExRx.net exercise database. Input: max exercises per muscle group (default 20). Returns: path to saved JSONL file with exercise data."
)


if __name__ == "__main__":
    # Test the scraper
    print("Testing ExRx Exercise Scraper...")
    result = scrape_exrx_exercises(max_per_category=2)
    print(result)
