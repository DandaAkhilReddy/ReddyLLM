"""
Data Validation and Processing Pipeline
Validates, deduplicates, and processes collected fitness data
"""

import json
import jsonlines
from pathlib import Path
from typing import List, Dict, Set
import logging
from collections import defaultdict
import hashlib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FitnessDataValidator:
    """Validates and processes collected fitness data"""

    def __init__(self, input_dirs: List[str], output_dir: str = "data/processed"):
        self.input_dirs = [Path(d) for d in input_dirs]
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Track seen content hashes for deduplication
        self.seen_hashes: Set[str] = set()

        # Statistics
        self.stats = {
            "total_raw": 0,
            "duplicates": 0,
            "too_short": 0,
            "too_long": 0,
            "invalid_format": 0,
            "valid": 0,
            "by_category": defaultdict(int)
        }

    def compute_hash(self, text: str) -> str:
        """Compute hash of text for deduplication"""
        return hashlib.md5(text.encode('utf-8')).hexdigest()

    def validate_pretrain_sample(self, sample: Dict) -> bool:
        """Validate pretraining data sample"""
        try:
            # Check required fields
            if "text" not in sample or "source" not in sample or "category" not in sample:
                self.stats["invalid_format"] += 1
                return False

            text = sample["text"]

            # Check length constraints
            if len(text) < 50:
                self.stats["too_short"] += 1
                return False

            if len(text) > 4000:
                self.stats["too_long"] += 1
                return False

            # Check for duplicates
            text_hash = self.compute_hash(text)
            if text_hash in self.seen_hashes:
                self.stats["duplicates"] += 1
                return False

            self.seen_hashes.add(text_hash)
            return True

        except Exception as e:
            logger.error(f"Validation error: {e}")
            self.stats["invalid_format"] += 1
            return False

    def validate_sft_sample(self, sample: Dict) -> bool:
        """Validate SFT (instruction tuning) data sample"""
        try:
            # Check required fields
            if "conversations" not in sample:
                self.stats["invalid_format"] += 1
                return False

            conversations = sample["conversations"]

            # Must have at least one exchange
            if len(conversations) < 2:
                self.stats["invalid_format"] += 1
                return False

            # Check conversation format
            for turn in conversations:
                if "content" not in turn:
                    self.stats["invalid_format"] += 1
                    return False

            # Get full conversation text for deduplication
            full_text = " ".join([turn["content"] for turn in conversations])

            # Check for duplicates
            text_hash = self.compute_hash(full_text)
            if text_hash in self.seen_hashes:
                self.stats["duplicates"] += 1
                return False

            self.seen_hashes.add(text_hash)
            return True

        except Exception as e:
            logger.error(f"Validation error: {e}")
            self.stats["invalid_format"] += 1
            return False

    def process_directory(self, input_dir: Path, is_sft: bool = False) -> List[Dict]:
        """Process all JSONL files in a directory"""
        logger.info(f"Processing directory: {input_dir}")

        valid_samples = []

        # Find all JSONL files
        jsonl_files = list(input_dir.glob("*.jsonl"))

        if not jsonl_files:
            logger.warning(f"No JSONL files found in {input_dir}")
            return []

        for jsonl_file in jsonl_files:
            logger.info(f"Processing file: {jsonl_file.name}")

            try:
                with jsonlines.open(jsonl_file) as reader:
                    for sample in reader:
                        self.stats["total_raw"] += 1

                        # Validate based on type
                        if is_sft:
                            is_valid = self.validate_sft_sample(sample)
                        else:
                            is_valid = self.validate_pretrain_sample(sample)

                        if is_valid:
                            valid_samples.append(sample)
                            self.stats["valid"] += 1

                            # Track by category
                            category = sample.get("category", "unknown")
                            self.stats["by_category"][category] += 1

            except Exception as e:
                logger.error(f"Error processing {jsonl_file}: {e}")

        return valid_samples

    def process_all_data(self):
        """Process all collected data"""
        logger.info("=" * 80)
        logger.info("REDDYLLM DATA VALIDATION AND PROCESSING")
        logger.info("=" * 80)

        # Process pretraining data
        pretrain_samples = []
        pretrain_dirs = ["data/raw/wikipedia", "data/raw/exrx", "data/raw/pubmed", "data/raw/usda"]

        for dir_path in pretrain_dirs:
            if Path(dir_path).exists():
                samples = self.process_directory(Path(dir_path), is_sft=False)
                pretrain_samples.extend(samples)

        # Process SFT data
        sft_samples = []
        sft_dir = Path("data/raw/forums")

        if sft_dir.exists():
            sft_samples = self.process_directory(sft_dir, is_sft=True)

        # Save processed data
        self.save_processed_data(pretrain_samples, sft_samples)

        # Print summary
        self._print_summary(pretrain_samples, sft_samples)

    def save_processed_data(self, pretrain_samples: List[Dict], sft_samples: List[Dict]):
        """Save validated and deduplicated data"""
        logger.info("\nSaving processed data...")

        # Save pretraining data
        pretrain_path = self.output_dir / "fitness_pretrain_processed.jsonl"
        with jsonlines.open(pretrain_path, mode='w') as writer:
            writer.write_all(pretrain_samples)
        logger.info(f"Saved {len(pretrain_samples)} pretraining samples to {pretrain_path}")

        # Save SFT data
        sft_path = self.output_dir / "fitness_sft_processed.jsonl"
        with jsonlines.open(sft_path, mode='w') as writer:
            writer.write_all(sft_samples)
        logger.info(f"Saved {len(sft_samples)} SFT samples to {sft_path}")

        # Create train/eval splits
        self._create_splits(pretrain_samples, sft_samples)

    def _create_splits(self, pretrain_samples: List[Dict], sft_samples: List[Dict], eval_ratio: float = 0.1):
        """Create train/eval splits"""
        import random
        random.seed(42)

        logger.info("\nCreating train/eval splits...")

        # Split pretraining data
        random.shuffle(pretrain_samples)
        pretrain_split_idx = int(len(pretrain_samples) * (1 - eval_ratio))
        pretrain_train = pretrain_samples[:pretrain_split_idx]
        pretrain_eval = pretrain_samples[pretrain_split_idx:]

        # Save pretrain splits
        with jsonlines.open(self.output_dir / "fitness_pretrain_train.jsonl", mode='w') as writer:
            writer.write_all(pretrain_train)
        with jsonlines.open(self.output_dir / "fitness_pretrain_eval.jsonl", mode='w') as writer:
            writer.write_all(pretrain_eval)

        logger.info(f"Pretrain split: {len(pretrain_train)} train, {len(pretrain_eval)} eval")

        # Split SFT data
        random.shuffle(sft_samples)
        sft_split_idx = int(len(sft_samples) * (1 - eval_ratio))
        sft_train = sft_samples[:sft_split_idx]
        sft_eval = sft_samples[sft_split_idx:]

        # Save SFT splits
        with jsonlines.open(self.output_dir / "fitness_sft_train.jsonl", mode='w') as writer:
            writer.write_all(sft_train)
        with jsonlines.open(self.output_dir / "fitness_sft_eval.jsonl", mode='w') as writer:
            writer.write_all(sft_eval)

        logger.info(f"SFT split: {len(sft_train)} train, {len(sft_eval)} eval")

    def _print_summary(self, pretrain_samples: List[Dict], sft_samples: List[Dict]):
        """Print processing summary"""
        logger.info("\n" + "=" * 80)
        logger.info("DATA PROCESSING SUMMARY")
        logger.info("=" * 80)

        logger.info(f"\nRaw Data Statistics:")
        logger.info(f"  Total raw samples: {self.stats['total_raw']}")
        logger.info(f"  Duplicates removed: {self.stats['duplicates']}")
        logger.info(f"  Too short: {self.stats['too_short']}")
        logger.info(f"  Too long: {self.stats['too_long']}")
        logger.info(f"  Invalid format: {self.stats['invalid_format']}")
        logger.info(f"  Valid samples: {self.stats['valid']}")

        logger.info(f"\nProcessed Data:")
        logger.info(f"  Pretraining samples: {len(pretrain_samples)}")
        logger.info(f"  SFT samples: {len(sft_samples)}")
        logger.info(f"  Total: {len(pretrain_samples) + len(sft_samples)}")

        logger.info(f"\nSamples by Category:")
        for category, count in sorted(self.stats["by_category"].items()):
            logger.info(f"  {category}: {count}")

        logger.info(f"\nOutput Directory: {self.output_dir}")
        logger.info("\nReady for Phase 3: GPU Training!")


def main():
    """Main entry point"""

    input_dirs = [
        "data/raw/wikipedia",
        "data/raw/exrx",
        "data/raw/pubmed",
        "data/raw/usda",
        "data/raw/forums"
    ]

    validator = FitnessDataValidator(input_dirs)
    validator.process_all_data()


if __name__ == "__main__":
    main()
