"""
PubMed Fitness Research Scraper Tool for MotleyCrew
Scrapes fitness and exercise science research abstracts from PubMed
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


class PubMedFitnessScraper:
    """Scrapes fitness research abstracts from PubMed"""

    def __init__(self, output_dir: str = "data/raw/pubmed"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.base_url = "https://pubmed.ncbi.nlm.nih.gov"
        self.search_terms = [
            "strength training",
            "resistance exercise",
            "cardiovascular exercise",
            "exercise physiology",
            "sports nutrition",
            "muscle hypertrophy",
            "exercise metabolism",
            "athletic performance",
            "exercise recovery",
            "training adaptations"
        ]

        self.headers = {
            'User-Agent': 'ReddyLLM/1.0 (fitness AI research; educational use)'
        }

    def search_pubmed(self, query: str, max_results: int = 50) -> List[str]:
        """Search PubMed and get article IDs"""
        try:
            # Use E-utilities API for proper access
            search_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
            params = {
                'db': 'pubmed',
                'term': query,
                'retmax': max_results,
                'retmode': 'json',
                'sort': 'relevance'
            }

            response = requests.get(search_url, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()

            data = response.json()
            pmids = data.get('esearchresult', {}).get('idlist', [])

            logger.info(f"Found {len(pmids)} articles for query: {query}")
            return pmids

        except Exception as e:
            logger.error(f"Error searching PubMed for '{query}': {e}")
            return []

    def fetch_abstract(self, pmid: str) -> Optional[Dict]:
        """Fetch abstract for a single PubMed ID"""
        try:
            fetch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
            params = {
                'db': 'pubmed',
                'id': pmid,
                'retmode': 'xml',
                'rettype': 'abstract'
            }

            response = requests.get(fetch_url, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()

            # Parse XML
            soup = BeautifulSoup(response.content, 'xml')

            # Extract fields
            title_elem = soup.find('ArticleTitle')
            abstract_elem = soup.find('AbstractText')

            title = title_elem.get_text() if title_elem else "No Title"
            abstract = abstract_elem.get_text() if abstract_elem else ""

            if not abstract or len(abstract) < 100:
                return None

            # Create structured sample
            sample = {
                "text": f"Title: {title}\n\nAbstract: {abstract}",
                "source": f"pubmed_{pmid}",
                "category": "exercise_science",
                "metadata": {
                    "pmid": pmid,
                    "title": title,
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
                }
            }

            return sample

        except Exception as e:
            logger.error(f"Error fetching abstract for PMID {pmid}: {e}")
            return None

    def scrape_by_topics(self, max_per_topic: int = 50) -> List[Dict]:
        """Scrape abstracts for multiple research topics"""
        logger.info(f"Starting PubMed scraping for {len(self.search_terms)} topics...")

        all_samples = []

        for topic in self.search_terms:
            logger.info(f"Searching for: {topic}")

            # Search for articles
            pmids = self.search_pubmed(topic, max_results=max_per_topic)

            # Fetch abstracts
            for i, pmid in enumerate(pmids[:max_per_topic], 1):
                logger.info(f"Fetching abstract {i}/{len(pmids[:max_per_topic])}: PMID {pmid}")

                sample = self.fetch_abstract(pmid)
                if sample:
                    all_samples.append(sample)

                # Be respectful to NCBI servers - rate limit
                time.sleep(0.4)  # Max 3 requests per second per NCBI guidelines

            # Delay between topics
            time.sleep(1)

        logger.info(f"Scraped {len(all_samples)} abstracts from PubMed")
        return all_samples

    def save_samples(self, samples: List[Dict], filename: str = "pubmed_fitness.jsonl"):
        """Save samples to JSONL file"""
        output_path = self.output_dir / filename

        with jsonlines.open(output_path, mode='w') as writer:
            writer.write_all(samples)

        logger.info(f"Saved {len(samples)} samples to {output_path}")
        return str(output_path)


def scrape_pubmed_fitness(max_per_topic: int = 50) -> str:
    """Main function callable by MotleyCrew agents"""
    scraper = PubMedFitnessScraper()
    samples = scraper.scrape_by_topics(max_per_topic=max_per_topic)
    output_path = scraper.save_samples(samples)

    return f"Successfully scraped {len(samples)} PubMed fitness research abstracts. Saved to: {output_path}"


# Create LangChain Tool for MotleyCrew
pubmed_scraper_tool = Tool(
    name="pubmed_fitness_scraper",
    func=lambda x: scrape_pubmed_fitness(max_per_topic=int(x) if x else 50),
    description="Scrapes fitness and exercise science research abstracts from PubMed. Input: max articles per topic (default 50). Returns: path to saved JSONL file with research data."
)


if __name__ == "__main__":
    # Test the scraper
    print("Testing PubMed Fitness Scraper...")
    result = scrape_pubmed_fitness(max_per_topic=5)
    print(result)
