"""
Fitness Forums Scraper Tool for MotleyCrew
Scrapes Q&A pairs from fitness forums and Reddit for instruction tuning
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


class FitnessForumsScraper:
    """Scrapes fitness Q&A pairs from forums and Reddit"""

    def __init__(self, output_dir: str = "data/raw/forums"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Reddit fitness FAQ and wiki pages (publicly accessible)
        self.reddit_pages = [
            "https://www.reddit.com/r/Fitness/wiki/faq",
            "https://www.reddit.com/r/bodyweightfitness/wiki/faq",
            "https://www.reddit.com/r/gainit/wiki/index",
            "https://www.reddit.com/r/loseit/wiki/faq",
        ]

        self.headers = {
            'User-Agent': 'ReddyLLM/1.0 (fitness AI training; educational use)'
        }

    def scrape_reddit_wiki(self, url: str) -> List[Dict]:
        """Scrape Reddit wiki/FAQ pages for Q&A pairs"""
        try:
            logger.info(f"Scraping Reddit wiki: {url}")

            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Find Q&A sections
            qa_pairs = []

            # Look for headings followed by content
            headings = soup.find_all(['h1', 'h2', 'h3', 'h4'])

            for heading in headings:
                question = heading.get_text(strip=True)

                # Skip if too short
                if len(question) < 10:
                    continue

                # Get the content after the heading until the next heading
                answer_parts = []
                for sibling in heading.find_next_siblings():
                    if sibling.name in ['h1', 'h2', 'h3', 'h4']:
                        break
                    text = sibling.get_text(strip=True)
                    if text and len(text) > 20:
                        answer_parts.append(text)

                answer = " ".join(answer_parts)

                if len(answer) > 50:
                    qa_pairs.append({
                        "question": question,
                        "answer": answer[:1500],  # Limit answer length
                        "source": url
                    })

            logger.info(f"Extracted {len(qa_pairs)} Q&A pairs from {url}")
            return qa_pairs

        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return []

    def create_synthetic_qa_pairs(self) -> List[Dict]:
        """Create synthetic Q&A pairs based on fitness knowledge"""
        # This method creates high-quality seed data
        synthetic_pairs = [
            {
                "question": "What's the best way to build muscle mass?",
                "answer": "Building muscle mass requires three key components: progressive resistance training (lifting progressively heavier weights over time), adequate protein intake (1.6-2.2g per kg of body weight), and sufficient recovery (7-9 hours of sleep and rest days). Focus on compound exercises like squats, deadlifts, bench press, and rows, training each muscle group 2-3 times per week.",
                "source": "synthetic_fitness_knowledge"
            },
            {
                "question": "How much protein do I need for muscle growth?",
                "answer": "For optimal muscle growth, aim for 1.6 to 2.2 grams of protein per kilogram of body weight per day. For a 70kg (154lb) person, that's approximately 112-154g of protein daily. Distribute this across 3-4 meals for best results. Good sources include chicken, fish, eggs, dairy, legumes, and protein supplements.",
                "source": "synthetic_nutrition_knowledge"
            },
            {
                "question": "What's the difference between strength training and hypertrophy training?",
                "answer": "Strength training focuses on increasing maximum force output, typically using heavy weights (85-95% of 1RM) for low reps (1-5) with longer rest periods (3-5 min). Hypertrophy training aims to increase muscle size, using moderate weights (65-85% of 1RM) for moderate reps (6-12) with shorter rest (60-90 sec). Both are important and can be periodized in your training program.",
                "source": "synthetic_training_methodology"
            },
            {
                "question": "Should I do cardio if I want to build muscle?",
                "answer": "Yes, but in moderation. Cardiovascular exercise improves heart health, recovery, and work capacity. However, excessive cardio can interfere with muscle growth. Aim for 2-3 sessions of 20-30 minutes of moderate intensity cardio per week, preferably on non-lifting days or after your weight training. High-intensity interval training (HIIT) can be especially effective and time-efficient.",
                "source": "synthetic_training_methodology"
            },
            {
                "question": "What should I eat before and after a workout?",
                "answer": "Pre-workout (1-2 hours before): Consume a meal with carbohydrates and moderate protein, such as oatmeal with fruit and protein powder, or chicken with rice. Post-workout (within 2 hours): Have a meal with protein and carbohydrates to support recovery and muscle growth. Examples include a protein shake with banana, or chicken breast with sweet potato. Hydration is also crucial before, during, and after exercise.",
                "source": "synthetic_nutrition_knowledge"
            },
            {
                "question": "How do I prevent injuries while lifting weights?",
                "answer": "Injury prevention involves proper warm-up (5-10 minutes of light cardio and dynamic stretching), using correct form (quality over quantity), progressive overload (gradually increasing weight), adequate recovery (rest days and sleep), and listening to your body. If something hurts (sharp pain, not muscle fatigue), stop immediately. Consider working with a qualified coach to learn proper technique, especially for complex movements.",
                "source": "synthetic_sports_medicine"
            },
            {
                "question": "What's the best workout split for beginners?",
                "answer": "Beginners should start with a full-body routine 3 times per week, focusing on compound movements like squats, deadlifts, bench press, rows, and overhead press. This allows for adequate recovery while building a foundation of strength and technique. As you progress after 3-6 months, you can move to an upper/lower split or push/pull/legs routine, training 4-6 days per week.",
                "source": "synthetic_training_methodology"
            },
            {
                "question": "How long does it take to see results from working out?",
                "answer": "Neurological adaptations and strength gains can occur within 2-4 weeks. Visible muscle growth typically becomes noticeable after 6-8 weeks of consistent training. Significant body composition changes usually take 12-16 weeks. However, results vary based on training intensity, nutrition, recovery, genetics, and starting point. Consistency is key – focus on progressive overload and proper nutrition for sustainable long-term results.",
                "source": "synthetic_fitness_knowledge"
            },
            {
                "question": "What supplements are actually effective for muscle building?",
                "answer": "The most evidence-based supplements for muscle building are: 1) Protein powder (whey, casein, or plant-based) for convenient protein intake, 2) Creatine monohydrate (5g daily) for increased strength and muscle mass, 3) Caffeine for enhanced performance and focus. Other potentially beneficial supplements include beta-alanine and citrulline malate. However, supplements only work if you have a solid foundation of training, nutrition, and sleep. Focus on whole foods first.",
                "source": "synthetic_nutrition_knowledge"
            },
            {
                "question": "Is it better to train to failure or leave reps in reserve?",
                "answer": "Both approaches have benefits. Training to failure can maximize muscle fiber recruitment but increases fatigue and recovery time. A more sustainable approach is to leave 1-2 reps in reserve (RIR) on most sets, occasionally pushing to failure on isolation exercises or final sets. This allows for adequate stimulus while managing fatigue, enabling higher training volume and frequency. Beginners should rarely train to failure while learning proper form.",
                "source": "synthetic_training_methodology"
            }
        ]

        return synthetic_pairs

    def scrape_all_forums(self) -> List[Dict]:
        """Scrape all forum sources"""
        logger.info("Starting fitness forums scraping...")

        all_qa_pairs = []

        # Scrape Reddit wikis
        for url in self.reddit_pages:
            qa_pairs = self.scrape_reddit_wiki(url)
            all_qa_pairs.extend(qa_pairs)
            time.sleep(2)  # Be respectful

        # Add synthetic Q&A pairs (high quality seed data)
        synthetic_pairs = self.create_synthetic_qa_pairs()
        all_qa_pairs.extend(synthetic_pairs)

        logger.info(f"Collected {len(all_qa_pairs)} Q&A pairs from all sources")
        return all_qa_pairs

    def format_as_sft_data(self, qa_pairs: List[Dict]) -> List[Dict]:
        """Format Q&A pairs as SFT training data"""
        sft_samples = []

        for qa in qa_pairs:
            sample = {
                "conversations": [
                    {"role": "user", "content": qa["question"]},
                    {"role": "assistant", "content": qa["answer"]}
                ],
                "metadata": {
                    "source": qa.get("source", "unknown"),
                    "category": "fitness_qa"
                }
            }
            sft_samples.append(sample)

        return sft_samples

    def save_samples(self, samples: List[Dict], filename: str = "fitness_qa_pairs.jsonl"):
        """Save samples to JSONL file"""
        output_path = self.output_dir / filename

        with jsonlines.open(output_path, mode='w') as writer:
            writer.write_all(samples)

        logger.info(f"Saved {len(samples)} samples to {output_path}")
        return str(output_path)


def scrape_fitness_forums() -> str:
    """Main function callable by MotleyCrew agents"""
    scraper = FitnessForumsScraper()
    qa_pairs = scraper.scrape_all_forums()
    sft_samples = scraper.format_as_sft_data(qa_pairs)
    output_path = scraper.save_samples(sft_samples)

    return f"Successfully scraped {len(sft_samples)} fitness Q&A pairs for SFT. Saved to: {output_path}"


# Create LangChain Tool for MotleyCrew
forums_scraper_tool = Tool(
    name="fitness_forums_scraper",
    func=lambda x: scrape_fitness_forums(),
    description="Scrapes fitness Q&A pairs from forums and Reddit for instruction tuning. Returns: path to saved JSONL file with conversational data."
)


if __name__ == "__main__":
    # Test the scraper
    print("Testing Fitness Forums Scraper...")
    result = scrape_fitness_forums()
    print(result)
