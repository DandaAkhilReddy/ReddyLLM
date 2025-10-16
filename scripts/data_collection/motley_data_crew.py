"""
ReddyLLM Data Collection Crew - MotleyCrew Orchestrator
Coordinates multiple scraper agents to collect 50K+ fitness training samples
"""

import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# MotleyCrew imports
from motleycrew import MotleyCrew
from motleycrew.agents.langchain import ReActToolCallingMotleyAgent
from motleycrew.tasks import SimpleTask
from motleycrew.tools import MotleyTool, RetryConfig
from motleycrew.common import configure_logging

# Import our custom scraper tools
from wikipedia_scraper_tool import wikipedia_scraper_tool
from exrx_scraper_tool import exrx_scraper_tool
from pubmed_scraper_tool import pubmed_scraper_tool
from usda_scraper_tool import usda_scraper_tool
from forums_scraper_tool import forums_scraper_tool

# Configure logging
configure_logging()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()


class ReddyLLMDataCrew:
    """
    MotleyCrew-powered data collection system for ReddyLLM
    Orchestrates 5 specialized scraper agents to collect fitness training data
    """

    def __init__(self):
        self.crew = MotleyCrew()
        self.output_dir = Path("data/collected")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Track collection statistics
        self.stats = {
            "wikipedia": 0,
            "exrx": 0,
            "pubmed": 0,
            "usda": 0,
            "forums": 0,
            "total": 0
        }

    def create_scraper_agents(self):
        """Create specialized scraper agents with retry logic"""

        logger.info("Creating scraper agents...")

        # Wikipedia Agent - Scrapes fitness articles
        self.wikipedia_agent = ReActToolCallingMotleyAgent(
            name="Wikipedia Fitness Scraper",
            description="Expert at scraping fitness, exercise, and health articles from Wikipedia",
            prompt="""You are a specialized data collection agent for fitness knowledge.
            Your mission is to scrape comprehensive fitness information from Wikipedia.
            Focus on exercise science, anatomy, nutrition, and training methodology.

            {prompt}""",
            tools=[MotleyTool.from_supported_tool(
                wikipedia_scraper_tool,
                retry_config=RetryConfig(max_retries=3, retry_delay=2.0)
            )],
            verbose=True,
        )

        # ExRx Agent - Scrapes exercise database
        self.exrx_agent = ReActToolCallingMotleyAgent(
            name="ExRx Exercise Scraper",
            description="Expert at scraping exercise descriptions and techniques from ExRx.net",
            prompt="""You are a specialized data collection agent for exercise information.
            Your mission is to scrape detailed exercise descriptions, techniques, and muscle information from ExRx.
            Focus on proper form, target muscles, and exercise variations.

            {prompt}""",
            tools=[MotleyTool.from_supported_tool(
                exrx_scraper_tool,
                retry_config=RetryConfig(max_retries=3, retry_delay=2.0)
            )],
            verbose=True,
        )

        # PubMed Agent - Scrapes research abstracts
        self.pubmed_agent = ReActToolCallingMotleyAgent(
            name="PubMed Research Scraper",
            description="Expert at scraping fitness and exercise science research from PubMed",
            prompt="""You are a specialized data collection agent for scientific fitness research.
            Your mission is to scrape research abstracts from PubMed about exercise physiology, sports nutrition, and training science.
            Focus on evidence-based information and peer-reviewed research.

            {prompt}""",
            tools=[MotleyTool.from_supported_tool(
                pubmed_scraper_tool,
                retry_config=RetryConfig(max_retries=5, retry_delay=1.0)
            )],
            verbose=True,
        )

        # USDA Agent - Scrapes nutrition data
        self.usda_agent = ReActToolCallingMotleyAgent(
            name="USDA Nutrition Scraper",
            description="Expert at scraping nutrition information from USDA FoodData Central",
            prompt="""You are a specialized data collection agent for nutrition information.
            Your mission is to scrape detailed nutrition data from the USDA database.
            Focus on protein-rich foods, complex carbohydrates, and foods commonly used by fitness enthusiasts.

            {prompt}""",
            tools=[MotleyTool.from_supported_tool(
                usda_scraper_tool,
                retry_config=RetryConfig(max_retries=3, retry_delay=1.0)
            )],
            verbose=True,
        )

        # Forums Agent - Scrapes Q&A pairs
        self.forums_agent = ReActToolCallingMotleyAgent(
            name="Fitness Forums Scraper",
            description="Expert at scraping fitness Q&A pairs from forums and Reddit for instruction tuning",
            prompt="""You are a specialized data collection agent for fitness Q&A pairs.
            Your mission is to scrape question-answer pairs from fitness forums and Reddit.
            Focus on practical advice, common questions, and expert responses suitable for instruction tuning.

            {prompt}""",
            tools=[MotleyTool.from_supported_tool(
                forums_scraper_tool,
                retry_config=RetryConfig(max_retries=3, retry_delay=2.0)
            )],
            verbose=True,
        )

        logger.info("All scraper agents created successfully")

    def create_collection_tasks(self, wikipedia_count=100, exrx_count=20, pubmed_count=50, usda_count=10):
        """Create parallel data collection tasks"""

        logger.info("Creating data collection tasks...")

        # Task 1: Wikipedia scraping
        self.wiki_task = SimpleTask(
            crew=self.crew,
            agent=self.wikipedia_agent,
            name="Wikipedia Data Collection",
            description=f"Scrape {wikipedia_count} fitness-related articles from Wikipedia. Focus on exercise science, nutrition, anatomy, and training methodology.",
        )

        # Task 2: ExRx scraping
        self.exrx_task = SimpleTask(
            crew=self.crew,
            agent=self.exrx_agent,
            name="ExRx Exercise Database Collection",
            description=f"Scrape {exrx_count} exercises per muscle group from ExRx.net. Focus on proper form, target muscles, and exercise variations.",
        )

        # Task 3: PubMed scraping
        self.pubmed_task = SimpleTask(
            crew=self.crew,
            agent=self.pubmed_agent,
            name="PubMed Research Collection",
            description=f"Scrape {pubmed_count} research abstracts per topic from PubMed. Focus on exercise physiology, sports nutrition, and training science.",
        )

        # Task 4: USDA scraping
        self.usda_task = SimpleTask(
            crew=self.crew,
            agent=self.usda_agent,
            name="USDA Nutrition Database Collection",
            description=f"Scrape {usda_count} nutrition entries per food category from USDA. Focus on protein-rich foods and fitness-related nutrition.",
        )

        # Task 5: Forums scraping
        self.forums_task = SimpleTask(
            crew=self.crew,
            agent=self.forums_agent,
            name="Fitness Forums Q&A Collection",
            description="Scrape Q&A pairs from fitness forums and Reddit. Focus on practical advice and common questions for instruction tuning.",
        )

        logger.info("All collection tasks created successfully")

    def run_collection(self, wikipedia_count=100, exrx_count=20, pubmed_count=50, usda_count=10):
        """Execute the data collection crew"""

        logger.info("=" * 80)
        logger.info("REDDYLLM PHASE 2: DATA COLLECTION WITH MOTLEYCREW")
        logger.info("=" * 80)

        # Create agents and tasks
        self.create_scraper_agents()
        self.create_collection_tasks(wikipedia_count, exrx_count, pubmed_count, usda_count)

        logger.info("\nStarting multi-agent data collection...")
        logger.info("This will run all scrapers concurrently using MotleyCrew orchestration\n")

        try:
            # Run the crew (all tasks execute in parallel where possible)
            results = self.crew.run()

            logger.info("\n" + "=" * 80)
            logger.info("DATA COLLECTION COMPLETE")
            logger.info("=" * 80)

            self._print_summary()

            return results

        except Exception as e:
            logger.error(f"Error during data collection: {e}")
            raise

    def _print_summary(self):
        """Print collection summary"""

        # Count collected files
        import glob

        wikipedia_files = glob.glob("data/raw/wikipedia/*.jsonl")
        exrx_files = glob.glob("data/raw/exrx/*.jsonl")
        pubmed_files = glob.glob("data/raw/pubmed/*.jsonl")
        usda_files = glob.glob("data/raw/usda/*.jsonl")
        forums_files = glob.glob("data/raw/forums/*.jsonl")

        logger.info("\nData Collection Summary:")
        logger.info(f"  Wikipedia articles: {len(wikipedia_files)} files")
        logger.info(f"  ExRx exercises: {len(exrx_files)} files")
        logger.info(f"  PubMed abstracts: {len(pubmed_files)} files")
        logger.info(f"  USDA nutrition: {len(usda_files)} files")
        logger.info(f"  Forum Q&A pairs: {len(forums_files)} files")
        logger.info(f"  Total files: {len(wikipedia_files + exrx_files + pubmed_files + usda_files + forums_files)}")

        logger.info("\nNext Steps:")
        logger.info("  1. Run validation and deduplication")
        logger.info("  2. Process and merge all collected data")
        logger.info("  3. Create train/eval splits")
        logger.info("  4. Begin Phase 3: GPU Training")


def main():
    """Main entry point"""

    # Create and run the data collection crew
    crew = ReddyLLMDataCrew()

    # Configure collection parameters
    # Adjust these based on your target dataset size
    crew.run_collection(
        wikipedia_count=100,  # 100 Wikipedia articles
        exrx_count=20,        # 20 exercises per muscle group (~180 total)
        pubmed_count=50,      # 50 abstracts per topic (~500 total)
        usda_count=10         # 10 foods per query (~200 total)
        # Forums scraper gets all available Q&A pairs (~50-100)
    )

    logger.info("\n🎉 ReddyLLM Phase 2 Data Collection Complete!")
    logger.info("Ready for data validation and processing.")


if __name__ == "__main__":
    main()
