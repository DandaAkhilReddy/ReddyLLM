# ReddyLLM 🏋️‍♂️

**A Lightweight, Fitness-Specialized Large Language Model**

ReddyLLM is an open-source LLM trained specifically for fitness, nutrition, and health coaching applications. Built on the MiniMind architecture, it provides expert-level guidance while remaining efficient enough for mobile and edge deployment.

---

## 🎯 Features

- **Fitness-Domain Expertise**: Specialized knowledge in exercise science, nutrition, training methodology, and injury prevention
- **Lightweight Architecture**: 26M-104M parameters - perfect for mobile apps and wearables
- **Multiple Training Stages**: Pretraining, Supervised Fine-Tuning (SFT), LoRA, and RLHF support
- **OpenAI-Compatible API**: Easy integration with existing applications
- **Mobile-First Design**: Optimized for on-device inference with llama.cpp
- **Privacy-Focused**: Run locally without sending health data to external servers

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- CUDA 12.2+ (for GPU training)
- 8GB+ GPU memory recommended
- 16GB+ RAM

### Installation

```bash
# Clone the repository
git clone https://github.com/reddyfit/reddyllm.git
cd reddyllm

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements-reddyllm.txt

# Verify installation
python scripts/training/train_fitness_llm.py --mode check
```

---

## 📊 Training Pipeline

### 1. Data Preparation

```bash
# Prepare your fitness data (see data/examples/ for format)
python scripts/data_prep/prepare_fitness_data.py
```

**Data Sources Needed:**
- Exercise databases (ExRx, ACE)
- Nutrition databases (USDA)
- Fitness textbooks (NASM, ACE, ACSM)
- Workout programs (verified)
- Q&A pairs (fitness coaching conversations)

See `data/examples/fitness_data_schema.json` for data format specifications.

### 2. Pretraining

```bash
# Train base model on fitness corpus
python scripts/training/train_fitness_llm.py \
  --mode pretrain \
  --config configs/training/fitness_pretrain_config.yaml
```

**Expected Training Time**: ~2 hours on NVIDIA 3090
**Cost**: <$1 on cloud GPU

### 3. Supervised Fine-Tuning

```bash
# Fine-tune on instruction-following tasks
python scripts/training/train_fitness_llm.py \
  --mode sft \
  --config configs/training/fitness_sft_config.yaml
```

### 4. Evaluation

```bash
# Evaluate model performance
python scripts/evaluation/eval_model.py \
  --model_path models/finetuned/sft \
  --eval_data data/evaluation/fitness_eval.jsonl
```

---

## 🔌 API Usage

### Start the API Server

```bash
# Start OpenAI-compatible API server
python api/server/fitness_api.py

# Server runs on http://localhost:8000
```

### API Examples

**Using curl:**

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "reddyllm-fitness",
    "messages": [
      {
        "role": "user",
        "content": "Design a 3-day workout split for muscle building"
      }
    ]
  }'
```

**Using Python:**

```python
import openai

openai.api_base = "http://localhost:8000/v1"
openai.api_key = "dummy"  # Not required for local

response = openai.ChatCompletion.create(
    model="reddyllm-fitness",
    messages=[
        {"role": "user", "content": "How much protein should I eat for muscle building?"}
    ]
)

print(response.choices[0].message.content)
```

---

## 📱 Mobile Deployment

### Convert to GGUF for llama.cpp

```bash
# Install llama.cpp
git clone https://github.com/ggerganov/llama.cpp
cd llama.cpp && make

# Convert ReddyLLM to GGUF format
python convert.py ../models/finetuned/sft

# Quantize for mobile
./quantize ../models/finetuned/sft/ggml-model-f16.gguf \
  ../models/mobile/reddyllm-q4_0.gguf q4_0
```

### iOS Integration

```swift
// Use with llama.swift
import LLM

let model = LLM(modelPath: "reddyllm-q4_0.gguf")
let response = model.generate(prompt: "Create a workout plan")
```

### Android Integration

```kotlin
// Use with llama.cpp Android
val model = LlamaModel("reddyllm-q4_0.gguf")
val response = model.generate("Create a workout plan")
```

---

## 🏗️ Project Structure

```
ReddyLLM/
├── model/              # Model architecture (from MiniMind)
├── trainer/            # Training logic
├── data/
│   ├── examples/       # Sample data and schemas
│   ├── raw/           # Your raw fitness data
│   ├── processed/     # Processed training data
│   └── training/      # Final training datasets
├── configs/
│   ├── training/      # Training configurations
│   └── inference/     # Inference configurations
├── scripts/
│   ├── data_prep/     # Data preparation scripts
│   ├── training/      # Training scripts
│   └── evaluation/    # Evaluation scripts
├── api/
│   ├── server/        # FastAPI server
│   └── client/        # Client libraries
├── models/
│   ├── pretrained/    # Pretrained checkpoints
│   ├── finetuned/     # Fine-tuned models
│   └── checkpoints/   # Training checkpoints
└── docs/              # Documentation
```

---

## 🎓 Use Cases

### Personal Training Apps
- Real-time form feedback
- Personalized workout generation
- Progress tracking and analysis

### Nutrition Apps
- Meal planning
- Macro calculations
- Dietary advice

### Wearable Integration
- Health metrics interpretation
- Recovery recommendations
- Training load management

### Fitness Coaching Platforms
- 24/7 AI coaching assistant
- Exercise library with instructions
- Injury prevention guidance

---

## 🔬 Model Architecture

Based on **MiniMind** architecture:
- **Type**: Transformer Decoder-only
- **Parameters**: 26M-104M (configurable)
- **Normalization**: RMSNorm
- **Activation**: SwiGLU
- **Position Encoding**: RoPE (Rotational Position Embedding)
- **Vocabulary**: 6,400 tokens (fitness-optimized)
- **Context Length**: 512 tokens (expandable)

**Optional**:
- Mixture of Experts (MoE) support
- LoRA fine-tuning
- Quantization (4-bit, 8-bit)

---

## 📈 Performance Metrics

| Metric | Target | Current |
|--------|--------|---------|
| Exercise Knowledge Accuracy | >90% | TBD |
| Nutrition Advice Quality | >85% | TBD |
| Response Relevance (BLEU) | >0.6 | TBD |
| Safety Score | >95% | TBD |
| Inference Speed (CPU) | <100ms | TBD |
| Model Size (Quantized) | <50MB | TBD |

*Metrics will be updated after initial training*

---

## 🛠️ Development Roadmap

### Phase 1: Foundation (Current)
- [x] Project setup and architecture
- [x] Data preparation pipeline
- [x] Training scripts
- [x] API server template
- [ ] Initial model training
- [ ] Evaluation framework

### Phase 2: Domain Specialization
- [ ] Curate large fitness dataset (10M+ tokens)
- [ ] Train base model
- [ ] Supervised fine-tuning on expert Q&A
- [ ] Safety and accuracy evaluation

### Phase 3: Production Features
- [ ] Mobile optimization (GGUF conversion)
- [ ] API authentication
- [ ] Rate limiting and caching
- [ ] Multi-language support
- [ ] Web UI for testing

### Phase 4: Advanced Features
- [ ] RLHF for response quality
- [ ] Multi-modal support (images/videos)
- [ ] Integration with wearables
- [ ] Real-time workout tracking
- [ ] Personalization engine

---

## 💡 Training Tips

### Cost Optimization
- Use spot instances on cloud GPU providers
- Enable gradient checkpointing for larger models
- Mixed precision (FP16/BF16) for faster training
- Gradient accumulation for effective larger batches

### Data Quality
- Prioritize expert-verified content
- Filter out medical diagnoses (refer to professionals)
- Balance different fitness domains
- Include diverse training methodologies

### Model Selection
- **26M**: Fast inference, basic knowledge (mobile)
- **52M**: Balanced performance (recommended)
- **104M**: Best quality, slower inference

---

## 🔒 Safety & Disclaimers

**Important**: ReddyLLM is designed for **fitness coaching only**, not medical diagnosis or treatment.

- Always recommend consulting healthcare professionals for injuries
- Include disclaimers about form check limitations
- Avoid prescriptive medical advice
- Emphasize gradual progression and safety

---

## 🤝 Contributing

We welcome contributions! See `CONTRIBUTING.md` for guidelines.

**Ways to contribute:**
- Curate fitness training data
- Improve model architecture
- Add evaluation benchmarks
- Create mobile integrations
- Write documentation

---

## 📄 License

MIT License - See `LICENSE` file for details

---

## 🙏 Acknowledgments

- **MiniMind**: Base architecture ([github.com/jingyaogong/minimind](https://github.com/jingyaogong/minimind))
- **llama.cpp**: Mobile inference ([github.com/ggerganov/llama.cpp](https://github.com/ggerganov/llama.cpp))
- **Hugging Face**: Training frameworks
- Fitness community for knowledge contribution

---

## 📞 Contact & Support

- **GitHub**: [github.com/reddyfit/reddyllm](https://github.com/reddyfit/reddyllm)
- **Issues**: Report bugs and feature requests
- **Discussions**: Community Q&A and ideas
- **Email**: reddyllm@reddyfit.com

---

## 🌟 Star History

If you find ReddyLLM useful, please star the repository!

---

**Built with 💪 by the ReddyFit Team**

*Making AI-powered fitness coaching accessible to everyone*
