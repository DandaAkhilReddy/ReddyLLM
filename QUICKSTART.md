# ReddyLLM Quick Start Guide

Get your fitness LLM up and running in 30 minutes!

---

## 🚦 Step 1: Environment Setup (5 minutes)

### Check Prerequisites

```bash
# Verify Python version (need 3.10+)
python --version

# Check if CUDA is available (optional but recommended)
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}')"
```

### Install Dependencies

```bash
cd ReddyLLM

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install core dependencies
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
pip install -r requirements-reddyllm.txt

# Verify installation
python scripts/training/train_fitness_llm.py --mode check
```

**Expected Output:**
```
✓ PyTorch version: 2.x.x
✓ CUDA available: True
✓ GPU: NVIDIA GeForce RTX 3090
✓ Transformers version: 4.x.x
✓ Environment check complete!
```

---

## 📦 Step 2: Prepare Sample Data (5 minutes)

### Option A: Use Example Data (Fastest)

```bash
# Copy example data to training directory
python scripts/data_prep/prepare_fitness_data.py

# This creates sample datasets for testing
```

### Option B: Prepare Your Own Data

Create data files in JSONL format:

**Pretraining Data** (`data/raw/my_fitness_corpus.jsonl`):
```json
{"text": "Progressive overload means gradually increasing weight or reps...", "source": "textbook", "category": "training_methodology"}
```

**Instruction Data** (`data/raw/my_qa_pairs.jsonl`):
```json
{"instruction": "How do I perform a proper squat?", "output": "Stand with feet shoulder-width apart...", "category": "exercise_technique"}
```

Then run:
```bash
python scripts/data_prep/prepare_fitness_data.py
```

---

## 🎯 Step 3: Start Training (15 minutes)

### Quick Training Test

```bash
# Test with minimal config (fast, for testing only)
python scripts/training/train_fitness_llm.py \
  --mode pretrain \
  --config configs/training/fitness_pretrain_config.yaml
```

This will:
1. Load the MiniMind model architecture
2. Load your training data
3. Start the training loop
4. Save checkpoints to `models/checkpoints/`

**Monitor Training:**
- Watch console for loss metrics
- Check `logs/pretrain/` for TensorBoard logs
- Use `wandb` if configured

---

## 🔧 Step 4: Test Your Model (5 minutes)

### Run Evaluation

```bash
python scripts/evaluation/eval_model.py \
  --model_path models/checkpoints/pretrain/checkpoint-1000 \
  --eval_data data/evaluation/fitness_eval.jsonl
```

### Start API Server

```bash
python api/server/fitness_api.py
```

Server starts at `http://localhost:8000`

### Test with curl

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "reddyllm-fitness",
    "messages": [{"role": "user", "content": "Explain progressive overload"}]
  }'
```

---

## 🎓 Step 5: Next Steps

### Improve Your Model

1. **Collect More Data**
   - Aim for 10M+ tokens for production quality
   - Include diverse fitness topics
   - Get expert review for accuracy

2. **Fine-Tune for Instructions**
   ```bash
   python scripts/training/train_fitness_llm.py \
     --mode sft \
     --config configs/training/fitness_sft_config.yaml
   ```

3. **Optimize for Production**
   - Quantize model for faster inference
   - Convert to GGUF for mobile
   - Add safety filters

### Integration Options

#### Web App
```python
import openai
openai.api_base = "http://localhost:8000/v1"

response = openai.ChatCompletion.create(
    model="reddyllm-fitness",
    messages=[{"role": "user", "content": "Design a workout"}]
)
```

#### Mobile App
```bash
# Convert to mobile format
python convert_to_gguf.py models/finetuned/sft

# Use with llama.cpp on iOS/Android
```

#### ReddyFit Integration
```python
from reddyllm import FitnessCoach

coach = FitnessCoach(model_path="models/finetuned/sft")
response = coach.generate_workout(
    user_level="beginner",
    goal="muscle_building",
    days_per_week=3
)
```

---

## 🐛 Troubleshooting

### CUDA Out of Memory
```bash
# Reduce batch size in config
batch_size: 16  # Try 8 or 4

# Enable gradient accumulation
gradient_accumulation_steps: 8
```

### Slow Training
```bash
# Use mixed precision
mixed_precision: "fp16"

# Reduce max_length
max_length: 256  # Instead of 512
```

### Import Errors
```bash
# Reinstall dependencies
pip install --upgrade -r requirements-reddyllm.txt

# Add project to Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Data Loading Issues
- Check JSONL format (one JSON object per line)
- Validate field names match schema
- Ensure UTF-8 encoding

---

## 📚 Additional Resources

- **Full Documentation**: See `README.md`
- **Data Schema**: `data/examples/fitness_data_schema.json`
- **Example Data**: `data/examples/sample_*.jsonl`
- **API Docs**: `http://localhost:8000/docs` (when server running)
- **Training Logs**: `logs/` directory

---

## 💬 Get Help

- **GitHub Issues**: Report bugs
- **Discussions**: Ask questions
- **Discord**: Join community (coming soon)

---

## ✅ Success Checklist

- [ ] Environment setup complete
- [ ] Dependencies installed
- [ ] Sample data prepared
- [ ] First training run successful
- [ ] Model checkpoint saved
- [ ] API server running
- [ ] Test query successful

**Congratulations! You've successfully set up ReddyLLM!** 🎉

Now you can:
- Collect fitness domain data
- Train on your own dataset
- Fine-tune for specific tasks
- Deploy to production
- Integrate with ReddyFit apps

---

**Questions?** Open an issue on GitHub or check the FAQ in README.md
