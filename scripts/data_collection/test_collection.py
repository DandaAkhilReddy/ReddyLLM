"""
Test Data Collection Script
Runs a small sample collection to validate all scrapers work correctly
"""

import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_wikipedia_scraper():
    """Test Wikipedia scraper with 5 articles"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 1: Wikipedia Scraper")
    logger.info("=" * 60)

    try:
        from wikipedia_scraper_tool import scrape_wikipedia_fitness
        result = scrape_wikipedia_fitness(max_articles=5)
        logger.info(f"✅ Wikipedia test: {result}")
        return True
    except Exception as e:
        logger.error(f"❌ Wikipedia test failed: {e}")
        return False


def test_exrx_scraper():
    """Test ExRx scraper with 2 exercises per group"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 2: ExRx Scraper")
    logger.info("=" * 60)

    try:
        from exrx_scraper_tool import scrape_exrx_exercises
        result = scrape_exrx_exercises(max_per_category=2)
        logger.info(f"✅ ExRx test: {result}")
        return True
    except Exception as e:
        logger.error(f"❌ ExRx test failed: {e}")
        return False


def test_pubmed_scraper():
    """Test PubMed scraper with 3 abstracts per topic"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 3: PubMed Scraper")
    logger.info("=" * 60)

    try:
        from pubmed_scraper_tool import scrape_pubmed_fitness
        result = scrape_pubmed_fitness(max_per_topic=3)
        logger.info(f"✅ PubMed test: {result}")
        return True
    except Exception as e:
        logger.error(f"❌ PubMed test failed: {e}")
        return False


def test_usda_scraper():
    """Test USDA scraper with 2 foods per query"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 4: USDA Scraper")
    logger.info("=" * 60)

    try:
        from usda_scraper_tool import scrape_usda_nutrition
        result = scrape_usda_nutrition(max_per_query=2)
        logger.info(f"✅ USDA test: {result}")
        return True
    except Exception as e:
        logger.error(f"❌ USDA test failed: {e}")
        return False


def test_forums_scraper():
    """Test forums scraper for Q&A pairs"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 5: Forums Scraper")
    logger.info("=" * 60)

    try:
        from forums_scraper_tool import scrape_fitness_forums
        result = scrape_fitness_forums()
        logger.info(f"✅ Forums test: {result}")
        return True
    except Exception as e:
        logger.error(f"❌ Forums test failed: {e}")
        return False


def count_collected_samples():
    """Count samples collected from all sources"""
    import jsonlines

    sources = {
        "Wikipedia": "data/raw/wikipedia/wikipedia_fitness.jsonl",
        "ExRx": "data/raw/exrx/exrx_exercises.jsonl",
        "PubMed": "data/raw/pubmed/pubmed_fitness.jsonl",
        "USDA": "data/raw/usda/usda_nutrition.jsonl",
        "Forums": "data/raw/forums/fitness_qa_pairs.jsonl"
    }

    total = 0
    logger.info("\n" + "=" * 60)
    logger.info("COLLECTION SUMMARY")
    logger.info("=" * 60)

    for source, path in sources.items():
        if Path(path).exists():
            try:
                with jsonlines.open(path) as reader:
                    count = len(list(reader))
                    logger.info(f"{source:15} {count:4} samples")
                    total += count
            except Exception as e:
                logger.error(f"{source:15} Error: {e}")
        else:
            logger.warning(f"{source:15} No data file found")

    logger.info("-" * 60)
    logger.info(f"{'TOTAL':15} {total:4} samples")
    logger.info("=" * 60)

    return total


def main():
    """Run all scraper tests"""
    logger.info("\n" + "=" * 60)
    logger.info("REDDYLLM DATA COLLECTION TEST SUITE")
    logger.info("=" * 60)
    logger.info("\nTesting all 5 scraper agents with small samples...")
    logger.info("This will take approximately 2-5 minutes.\n")

    results = {}

    # Test each scraper
    results['wikipedia'] = test_wikipedia_scraper()
    results['exrx'] = test_exrx_scraper()
    results['pubmed'] = test_pubmed_scraper()
    results['usda'] = test_usda_scraper()
    results['forums'] = test_forums_scraper()

    # Count collected samples
    total_samples = count_collected_samples()

    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("TEST RESULTS")
    logger.info("=" * 60)

    passed = sum(1 for v in results.values() if v)
    failed = len(results) - passed

    for scraper, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        logger.info(f"{scraper.capitalize():15} {status}")

    logger.info("-" * 60)
    logger.info(f"Passed: {passed}/5")
    logger.info(f"Failed: {failed}/5")
    logger.info(f"Total Samples: {total_samples}")
    logger.info("=" * 60)

    if passed == 5:
        logger.info("\n✅ All scrapers working! Ready for production collection.")
        logger.info("\nNext steps:")
        logger.info("1. Run: python data_validator.py")
        logger.info("2. Review sample quality manually")
        logger.info("3. Run full production collection with motley_data_crew.py")
    else:
        logger.warning(f"\n⚠️ {failed} scraper(s) failed. Check errors above and fix before production.")

    return passed == 5


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
