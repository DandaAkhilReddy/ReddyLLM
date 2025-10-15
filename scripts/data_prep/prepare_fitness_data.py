"""
ReddyLLM Data Preparation Script
Prepares fitness domain data for training
"""

import json
import jsonlines
from pathlib import Path
from typing import List, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FitnessDataPreparator:
    """Prepare and validate fitness training data"""

    def __init__(self, output_dir: str = "data/processed"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def validate_pretraining_sample(self, sample: Dict) -> bool:
        """Validate pretraining data sample"""
        required_fields = ["text", "source", "category"]

        if not all(field in sample for field in required_fields):
            return False

        text = sample["text"]
        if len(text) < 50 or len(text) > 2048:
            return False

        return True

    def validate_instruction_sample(self, sample: Dict) -> bool:
        """Validate instruction tuning sample"""
        required_fields = ["instruction", "output"]

        if not all(field in sample for field in required_fields):
            return False

        if len(sample["instruction"]) < 10:
            return False

        if len(sample["output"]) < 20:
            return False

        return True

    def prepare_pretraining_data(
        self,
        input_files: List[str],
        output_file: str = "fitness_pretrain.jsonl"
    ):
        """Prepare pretraining corpus"""
        logger.info("Preparing pretraining data...")

        output_path = self.output_dir / output_file
        valid_samples = 0
        invalid_samples = 0

        with jsonlines.open(output_path, mode='w') as writer:
            for input_file in input_files:
                logger.info(f"Processing {input_file}")

                try:
                    with jsonlines.open(input_file) as reader:
                        for sample in reader:
                            if self.validate_pretraining_sample(sample):
                                writer.write(sample)
                                valid_samples += 1
                            else:
                                invalid_samples += 1
                except Exception as e:
                    logger.error(f"Error processing {input_file}: {e}")

        logger.info(f"Pretraining data prepared: {valid_samples} valid, {invalid_samples} invalid")
        logger.info(f"Output: {output_path}")

    def prepare_instruction_data(
        self,
        input_files: List[str],
        output_file: str = "fitness_instructions.jsonl"
    ):
        """Prepare instruction tuning data"""
        logger.info("Preparing instruction tuning data...")

        output_path = self.output_dir / output_file
        valid_samples = 0
        invalid_samples = 0

        with jsonlines.open(output_path, mode='w') as writer:
            for input_file in input_files:
                logger.info(f"Processing {input_file}")

                try:
                    with jsonlines.open(input_file) as reader:
                        for sample in reader:
                            if self.validate_instruction_sample(sample):
                                # Format for training
                                formatted = self.format_instruction(sample)
                                writer.write(formatted)
                                valid_samples += 1
                            else:
                                invalid_samples += 1
                except Exception as e:
                    logger.error(f"Error processing {input_file}: {e}")

        logger.info(f"Instruction data prepared: {valid_samples} valid, {invalid_samples} invalid")
        logger.info(f"Output: {output_path}")

    def format_instruction(self, sample: Dict) -> Dict:
        """Format instruction sample for training"""
        instruction = sample["instruction"]
        input_text = sample.get("input", "")
        output = sample["output"]

        # Create conversation format
        if input_text:
            prompt = f"### User:\n{instruction}\n\nContext: {input_text}\n\n### Assistant:\n"
        else:
            prompt = f"### User:\n{instruction}\n\n### Assistant:\n"

        return {
            "text": prompt + output,
            "instruction": instruction,
            "response": output,
            "category": sample.get("category", "general"),
            "metadata": {
                "difficulty": sample.get("difficulty", "intermediate"),
                "verified": sample.get("verified", False)
            }
        }

    def split_train_eval(
        self,
        input_file: str,
        train_ratio: float = 0.9
    ):
        """Split data into train and eval sets"""
        logger.info(f"Splitting {input_file} into train/eval...")

        input_path = self.output_dir / input_file
        train_path = input_path.parent / f"train_{input_path.name}"
        eval_path = input_path.parent / f"eval_{input_path.name}"

        samples = []
        with jsonlines.open(input_path) as reader:
            samples = list(reader)

        # Shuffle
        import random
        random.seed(42)
        random.shuffle(samples)

        # Split
        split_idx = int(len(samples) * train_ratio)
        train_samples = samples[:split_idx]
        eval_samples = samples[split_idx:]

        # Write
        with jsonlines.open(train_path, mode='w') as writer:
            writer.write_all(train_samples)

        with jsonlines.open(eval_path, mode='w') as writer:
            writer.write_all(eval_samples)

        logger.info(f"Train samples: {len(train_samples)}")
        logger.info(f"Eval samples: {len(eval_samples)}")
        logger.info(f"Train: {train_path}")
        logger.info(f"Eval: {eval_path}")


def main():
    """Main data preparation pipeline"""
    preparator = FitnessDataPreparator(output_dir="data/training")

    # Example usage
    print("ReddyLLM Data Preparation")
    print("=" * 50)
    print("\nThis script prepares fitness data for training.")
    print("\nUsage:")
    print("1. Place your raw data files in data/raw/")
    print("2. Update the input_files lists below")
    print("3. Run this script")
    print("\nCurrent mode: Example demonstration")
    print("\nTo prepare real data, uncomment and modify the sections below:")
    print("""
    # Prepare pretraining data
    preparator.prepare_pretraining_data(
        input_files=[
            "data/raw/exercise_corpus.jsonl",
            "data/raw/nutrition_corpus.jsonl",
            "data/raw/health_articles.jsonl"
        ],
        output_file="fitness_pretrain.jsonl"
    )

    # Prepare instruction data
    preparator.prepare_instruction_data(
        input_files=[
            "data/raw/workout_qa.jsonl",
            "data/raw/nutrition_qa.jsonl",
            "data/raw/coaching_conversations.jsonl"
        ],
        output_file="fitness_instructions.jsonl"
    )

    # Split into train/eval
    preparator.split_train_eval("fitness_pretrain.jsonl")
    preparator.split_train_eval("fitness_instructions.jsonl")
    """)


if __name__ == "__main__":
    main()
