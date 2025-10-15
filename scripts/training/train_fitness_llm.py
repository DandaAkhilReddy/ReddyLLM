"""
ReddyLLM Training Script
Main training pipeline for fitness domain LLM
"""

import os
import sys
import yaml
import torch
from pathlib import Path
from dataclasses import dataclass
from typing import Optional
import logging

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class TrainingConfig:
    """Training configuration"""
    # Model
    model_name: str = "reddyllm-fitness"
    base_model_path: Optional[str] = None

    # Data
    train_file: str = "data/training/fitness_pretrain.jsonl"
    eval_file: str = "data/evaluation/fitness_eval.jsonl"
    max_length: int = 512

    # Training
    num_epochs: int = 3
    batch_size: int = 32
    gradient_accumulation_steps: int = 1
    learning_rate: float = 5e-4
    warmup_steps: int = 1000
    warmup_ratio: float = 0.0
    weight_decay: float = 0.01
    max_grad_norm: float = 1.0
    packing: bool = False

    # Optimizer & Scheduler
    optimizer: str = "adamw"
    scheduler: str = "cosine"

    # Hardware
    device: str = "cuda" if torch.cuda.is_available() else "cpu"
    mixed_precision: bool = True

    # Output
    output_dir: str = "models/checkpoints"
    logging_steps: int = 100
    save_steps: int = 1000
    eval_steps: int = 1000
    save_total_limit: int = 3
    load_best_model_at_end: bool = False

    # Wandb
    use_wandb: bool = False
    wandb_project: str = "reddyllm-fitness"


def load_config(config_path: str) -> dict:
    """Load configuration from YAML file"""
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)

        # Convert learning_rate string to float if needed
        if 'training' in config and 'learning_rate' in config['training']:
            lr = config['training']['learning_rate']
            if isinstance(lr, str):
                config['training']['learning_rate'] = float(lr)

        return config


def setup_wandb(config: TrainingConfig):
    """Setup Weights & Biases logging"""
    if config.use_wandb:
        try:
            import wandb
            wandb.init(
                project=config.wandb_project,
                name=config.model_name,
                config=config.__dict__
            )
            logger.info("Wandb initialized")
        except ImportError:
            logger.warning("Wandb not installed, skipping logging")
            config.use_wandb = False


def check_environment():
    """Check training environment"""
    logger.info("=" * 60)
    logger.info("ReddyLLM Training Environment Check")
    logger.info("=" * 60)

    # PyTorch
    logger.info(f"PyTorch version: {torch.__version__}")
    logger.info(f"CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        logger.info(f"CUDA version: {torch.version.cuda}")
        logger.info(f"GPU: {torch.cuda.get_device_name(0)}")
        logger.info(f"GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")

    # Check for transformers
    try:
        import transformers
        logger.info(f"Transformers version: {transformers.__version__}")
    except ImportError:
        logger.error("Transformers not installed!")
        return False

    # Check for datasets
    try:
        import datasets
        logger.info(f"Datasets version: {datasets.__version__}")
    except ImportError:
        logger.error("Datasets not installed!")
        return False

    logger.info("=" * 60)
    return True


def train_pretrain(config: TrainingConfig):
    """Run pretraining"""
    logger.info("Starting pretraining...")
    logger.info(f"Config: {config}")

    try:
        from model.model_minimind import MiniMindConfig, MiniMindForCausalLM
        from dataset.lm_dataset import PretrainDataset
        from transformers import AutoTokenizer
        from torch.utils.data import DataLoader
        from torch import optim, nn
        import os

        # Initialize model config
        lm_config = MiniMindConfig(
            hidden_size=512,
            num_hidden_layers=8,
            num_attention_heads=8,
            vocab_size=6400,
            max_position_embeddings=config.max_length,
            use_moe=False
        )

        # Load tokenizer and model
        logger.info("Loading tokenizer...")
        tokenizer_path = os.path.join(os.path.dirname(__file__), '../../model')

        try:
            tokenizer = AutoTokenizer.from_pretrained(tokenizer_path)
        except Exception as e:
            logger.warning(f"Could not load tokenizer from {tokenizer_path}: {e}")
            logger.info("You'll need to train a tokenizer first or provide a pretrained one")
            return

        logger.info("Initializing model...")
        model = MiniMindForCausalLM(lm_config).to(config.device)
        num_params = sum(p.numel() for p in model.parameters() if p.requires_grad) / 1e6
        logger.info(f"Model parameters: {num_params:.3f}M")

        # Load dataset
        logger.info(f"Loading training data from {config.train_file}...")
        if not os.path.exists(config.train_file):
            logger.error(f"Training file not found: {config.train_file}")
            logger.info("Please prepare training data first using scripts/data_prep/prepare_fitness_data.py")
            return

        train_dataset = PretrainDataset(config.train_file, tokenizer, max_length=config.max_length)
        train_loader = DataLoader(
            train_dataset,
            batch_size=config.batch_size,
            shuffle=True,
            num_workers=0,
            pin_memory=True if config.device == "cuda" else False
        )

        logger.info(f"Training samples: {len(train_dataset)}")

        # Initialize optimizer
        optimizer = optim.AdamW(model.parameters(), lr=config.learning_rate)
        loss_fct = nn.CrossEntropyLoss(reduction='none')

        # Mixed precision training
        scaler = torch.cuda.amp.GradScaler() if config.mixed_precision and config.device == "cuda" else None

        # Training loop
        model.train()
        global_step = 0
        os.makedirs(config.output_dir, exist_ok=True)

        logger.info("Starting training loop...")
        for epoch in range(config.num_epochs):
            epoch_loss = 0
            for step, (X, Y, loss_mask) in enumerate(train_loader):
                X = X.to(config.device)
                Y = Y.to(config.device)
                loss_mask = loss_mask.to(config.device)

                # Forward pass
                if scaler:
                    with torch.cuda.amp.autocast():
                        res = model(X)
                        loss = loss_fct(
                            res.logits.view(-1, res.logits.size(-1)),
                            Y.view(-1)
                        ).view(Y.size())
                        loss = (loss * loss_mask).sum() / loss_mask.sum()
                        if hasattr(res, 'aux_loss'):
                            loss += res.aux_loss
                else:
                    res = model(X)
                    loss = loss_fct(
                        res.logits.view(-1, res.logits.size(-1)),
                        Y.view(-1)
                    ).view(Y.size())
                    loss = (loss * loss_mask).sum() / loss_mask.sum()
                    if hasattr(res, 'aux_loss'):
                        loss += res.aux_loss

                # Backward pass
                if scaler:
                    scaler.scale(loss).backward()
                    scaler.step(optimizer)
                    scaler.update()
                else:
                    loss.backward()
                    optimizer.step()

                optimizer.zero_grad()

                epoch_loss += loss.item()
                global_step += 1

                # Logging
                if global_step % config.logging_steps == 0:
                    avg_loss = epoch_loss / (step + 1)
                    logger.info(f"Epoch [{epoch+1}/{config.num_epochs}] Step [{global_step}] Loss: {avg_loss:.4f}")

                # Save checkpoint
                if global_step % config.save_steps == 0:
                    checkpoint_dir = os.path.join(config.output_dir, f"checkpoint-{global_step}")
                    os.makedirs(checkpoint_dir, exist_ok=True)
                    torch.save(model.state_dict(), os.path.join(checkpoint_dir, "pytorch_model.bin"))
                    logger.info(f"Saved checkpoint to {checkpoint_dir}")

            # End of epoch
            avg_epoch_loss = epoch_loss / len(train_loader)
            logger.info(f"Epoch [{epoch+1}/{config.num_epochs}] completed. Average loss: {avg_epoch_loss:.4f}")

        # Save final model
        final_dir = os.path.join(config.output_dir, "final")
        os.makedirs(final_dir, exist_ok=True)
        torch.save(model.state_dict(), os.path.join(final_dir, "pytorch_model.bin"))
        logger.info(f"Training completed! Final model saved to {final_dir}")

    except ImportError as e:
        logger.error(f"Import error: {e}")
        logger.info("Please install required dependencies: pip install -r requirements-reddyllm.txt")
    except Exception as e:
        logger.error(f"Training error: {e}")
        import traceback
        traceback.print_exc()


def train_sft(config: TrainingConfig):
    """Run supervised fine-tuning"""
    logger.info("Starting supervised fine-tuning...")
    logger.info(f"Config: {config}")

    try:
        from model.model_minimind import MiniMindConfig, MiniMindForCausalLM
        from dataset.lm_dataset import SFTDataset
        from transformers import AutoTokenizer
        from torch.utils.data import DataLoader
        from torch import optim, nn
        import os

        # Initialize model config
        lm_config = MiniMindConfig(
            hidden_size=512,
            num_hidden_layers=8,
            num_attention_heads=8,
            vocab_size=6400,
            max_position_embeddings=config.max_length,
            use_moe=False
        )

        # Load tokenizer
        logger.info("Loading tokenizer...")
        tokenizer_path = os.path.join(os.path.dirname(__file__), '../../model')

        try:
            tokenizer = AutoTokenizer.from_pretrained(tokenizer_path)
        except Exception as e:
            logger.warning(f"Could not load tokenizer from {tokenizer_path}: {e}")
            logger.info("You'll need to train a tokenizer first or provide a pretrained one")
            return

        # Load pretrained model
        logger.info("Loading pretrained model...")
        model = MiniMindForCausalLM(lm_config)

        # Try to load pretrained weights
        pretrain_path = os.path.join(config.output_dir, "../pretrain/final/pytorch_model.bin")
        if config.base_model_path:
            pretrain_path = config.base_model_path
        elif os.path.exists(pretrain_path):
            pass
        else:
            logger.warning("No pretrained model found. Training from scratch.")
            pretrain_path = None

        if pretrain_path and os.path.exists(pretrain_path):
            logger.info(f"Loading weights from {pretrain_path}")
            state_dict = torch.load(pretrain_path, map_location=config.device)
            model.load_state_dict(state_dict, strict=False)
        else:
            logger.warning("Starting from randomly initialized weights")

        model = model.to(config.device)
        num_params = sum(p.numel() for p in model.parameters() if p.requires_grad) / 1e6
        logger.info(f"Model parameters: {num_params:.3f}M")

        # Load dataset
        logger.info(f"Loading instruction data from {config.train_file}...")
        if not os.path.exists(config.train_file):
            logger.error(f"Training file not found: {config.train_file}")
            logger.info("Please prepare instruction data first using scripts/data_prep/prepare_fitness_data.py")
            return

        train_dataset = SFTDataset(config.train_file, tokenizer, max_length=config.max_length)
        train_loader = DataLoader(
            train_dataset,
            batch_size=config.batch_size,
            shuffle=True,
            num_workers=0,
            pin_memory=True if config.device == "cuda" else False
        )

        logger.info(f"Training samples: {len(train_dataset)}")

        # Initialize optimizer with lower learning rate for fine-tuning
        optimizer = optim.AdamW(model.parameters(), lr=config.learning_rate)
        loss_fct = nn.CrossEntropyLoss(reduction='none')

        # Mixed precision training
        scaler = torch.cuda.amp.GradScaler() if config.mixed_precision and config.device == "cuda" else None

        # Training loop
        model.train()
        global_step = 0
        os.makedirs(config.output_dir, exist_ok=True)

        logger.info("Starting fine-tuning loop...")
        for epoch in range(config.num_epochs):
            epoch_loss = 0
            for step, (X, Y, loss_mask) in enumerate(train_loader):
                X = X.to(config.device)
                Y = Y.to(config.device)
                loss_mask = loss_mask.to(config.device)

                # Forward pass
                if scaler:
                    with torch.cuda.amp.autocast():
                        res = model(X)
                        loss = loss_fct(
                            res.logits.view(-1, res.logits.size(-1)),
                            Y.view(-1)
                        ).view(Y.size())
                        loss = (loss * loss_mask).sum() / loss_mask.sum()
                        if hasattr(res, 'aux_loss'):
                            loss += res.aux_loss
                else:
                    res = model(X)
                    loss = loss_fct(
                        res.logits.view(-1, res.logits.size(-1)),
                        Y.view(-1)
                    ).view(Y.size())
                    loss = (loss * loss_mask).sum() / loss_mask.sum()
                    if hasattr(res, 'aux_loss'):
                        loss += res.aux_loss

                # Backward pass
                if scaler:
                    scaler.scale(loss).backward()
                    scaler.step(optimizer)
                    scaler.update()
                else:
                    loss.backward()
                    optimizer.step()

                optimizer.zero_grad()

                epoch_loss += loss.item()
                global_step += 1

                # Logging
                if global_step % config.logging_steps == 0:
                    avg_loss = epoch_loss / (step + 1)
                    logger.info(f"Epoch [{epoch+1}/{config.num_epochs}] Step [{global_step}] Loss: {avg_loss:.4f}")

                # Save checkpoint
                if global_step % config.save_steps == 0:
                    checkpoint_dir = os.path.join(config.output_dir, f"checkpoint-{global_step}")
                    os.makedirs(checkpoint_dir, exist_ok=True)
                    torch.save(model.state_dict(), os.path.join(checkpoint_dir, "pytorch_model.bin"))
                    logger.info(f"Saved checkpoint to {checkpoint_dir}")

            # End of epoch
            avg_epoch_loss = epoch_loss / len(train_loader)
            logger.info(f"Epoch [{epoch+1}/{config.num_epochs}] completed. Average loss: {avg_epoch_loss:.4f}")

        # Save final model
        final_dir = os.path.join(config.output_dir, "final")
        os.makedirs(final_dir, exist_ok=True)
        torch.save(model.state_dict(), os.path.join(final_dir, "pytorch_model.bin"))
        logger.info(f"Fine-tuning completed! Final model saved to {final_dir}")

    except ImportError as e:
        logger.error(f"Import error: {e}")
        logger.info("Please install required dependencies: pip install -r requirements-reddyllm.txt")
    except Exception as e:
        logger.error(f"Training error: {e}")
        import traceback
        traceback.print_exc()


def main():
    """Main training entry point"""
    import argparse

    parser = argparse.ArgumentParser(description="ReddyLLM Training")
    parser.add_argument(
        "--config",
        type=str,
        default="configs/training/fitness_pretrain_config.yaml",
        help="Path to config file"
    )
    parser.add_argument(
        "--mode",
        type=str,
        choices=["pretrain", "sft", "check"],
        default="check",
        help="Training mode"
    )

    args = parser.parse_args()

    # Check environment
    if not check_environment():
        logger.error("Environment check failed!")
        return

    # Load config if provided
    if args.mode != "check":
        if os.path.exists(args.config):
            config_dict = load_config(args.config)
            # Merge training and data configs
            training_params = config_dict.get('training', {})
            data_params = config_dict.get('data', {})
            # Merge data params into training params
            if 'train_file' in data_params:
                training_params['train_file'] = data_params['train_file']
            if 'eval_file' in data_params:
                training_params['eval_file'] = data_params['eval_file']
            if 'max_length' in data_params:
                training_params['max_length'] = data_params['max_length']
            # Get output_dir from output section if available
            output_params = config_dict.get('output', {})
            if 'output_dir' in output_params:
                training_params['output_dir'] = output_params['output_dir']
            config = TrainingConfig(**training_params)
        else:
            logger.warning(f"Config not found: {args.config}, using defaults")
            config = TrainingConfig()

        setup_wandb(config)

        # Run training
        if args.mode == "pretrain":
            train_pretrain(config)
        elif args.mode == "sft":
            train_sft(config)
    else:
        logger.info("\nEnvironment check complete!")
        logger.info("\nNext steps:")
        logger.info("1. Install dependencies: pip install -r requirements-reddyllm.txt")
        logger.info("2. Prepare your data: python scripts/data_prep/prepare_fitness_data.py")
        logger.info("3. Run pretraining: python scripts/training/train_fitness_llm.py --mode pretrain")
        logger.info("4. Run SFT: python scripts/training/train_fitness_llm.py --mode sft")


if __name__ == "__main__":
    main()
