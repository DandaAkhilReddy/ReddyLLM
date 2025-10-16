# 🏋️ ReddyLLM

> **Fitness Domain Large Language Model - Your AI Personal Training Assistant**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-ee4c2c.svg)](https://pytorch.org/)
[![MotleyCrew](https://img.shields.io/badge/MotleyCrew-0.3.3-purple.svg)](https://github.com/MotleyAI/motleycrew)
[![Phase](https://img.shields.io/badge/Phase-2B%20Complete-green.svg)]()

<div align="center">

**A specialized LLM trained on fitness, nutrition, and exercise science**

*Built with MotleyCrew Multi-Agent System • Powered by MiniMind Architecture*

[📚 Documentation](#-documentation) • [🚀 Quick Start](#-quick-start) • [🎯 Features](#-features) • [🗺️ Roadmap](#%EF%B8%8F-roadmap)

</div>

---

## 🌟 What is ReddyLLM?

ReddyLLM is an **open-source, domain-specific large language model** fine-tuned for fitness, nutrition, and health coaching. Unlike general-purpose LLMs, ReddyLLM is specifically trained on:

- 📖 **Exercise Science** - Biomechanics, training methodologies, muscle anatomy
- 🥗 **Nutrition** - Macronutrients, meal planning, sports nutrition
- 🔬 **Research** - Peer-reviewed studies from PubMed
- 💬 **Real Conversations** - Q&A pairs from fitness communities

**Perfect For**: Fitness apps, workout planning, nutrition advice, personal training assistants, health chatbots

---

## ✨ Key Features

### 🤖 MotleyCrew Multi-Agent Data Collection
Automated data scraping with 5 specialized agents working in parallel:

| Agent | Source | Status | Data Type |
|-------|--------|--------|-----------|
| 📚 Wikipedia | Wikipedia | ✅ Working | Exercise & nutrition articles |
| 🔬 PubMed | NCBI/PubMed | ✅ Working | Scientific research abstracts |
| 🥗 USDA | FoodData Central | ✅ Working | Nutrition information |
| 💬 Forums | Reddit FAQs | ✅ Working | Q&A conversations |
| 🏋️ ExRx | ExRx.net | ⚠️ Needs API | Exercise database |

### 📊 Current Dataset (Phase 2B)
- **174 validated samples** collected and processed
- **53 pretraining samples** (47 train, 6 eval)
- **121 instruction pairs** (108 train, 13 eval)
- **Production-ready** train/eval splits

### 🧠 Model Architecture
- **MiniMind Transformer** - Lightweight decoder-only architecture
- **26M parameters** - Efficient for mobile deployment
- **6400 vocab tokenizer** - Fitness-domain optimized
- **Training**: Pretraining → SFT → Optional LoRA/DPO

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

### 1. Data Collection (✅ Phase 2B Complete)

```bash
# Automated collection with MotleyCrew (already completed)
cd scripts/data_collection
python test_collection.py  # Test run (174 samples collected)

# Full production collection (when ready)
python motley_data_crew.py --wikipedia 500 --pubmed 1000 --usda 300 --forums all
```

**✅ Data Already Collected (Phase 2B):**
- ✅ 5 Wikipedia articles (exercise science & nutrition)
- ✅ 30 PubMed research abstracts
- ✅ 20 USDA nutrition entries
- ✅ 121 Reddit Q&A pairs from fitness communities
- ✅ **Total: 174 validated samples ready for training**

See `PHASE2B_TEST_COLLECTION_COMPLETE.md` for detailed collection results.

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
├── model/                           # 🧠 MiniMind Architecture
│   ├── LMConfig.py                 # Model configuration
│   ├── model.py                    # Transformer implementation
│   └── tokenizer.py                # Custom tokenizer (6400 vocab)
│
├── trainer/                        # 🏋️ Training Logic
│   ├── train.py                    # Main training loop
│   └── utils.py                    # Training utilities
│
├── data/                           # 📊 Dataset Management
│   ├── raw/                        # Raw scraped data
│   │   ├── wikipedia/             # 5 fitness articles (✅)
│   │   ├── pubmed/                # 30 research abstracts (✅)
│   │   ├── usda/                  # 20 nutrition entries (✅)
│   │   └── forums/                # 121 Q&A pairs (✅)
│   │
│   ├── processed/                 # ✅ Production-ready datasets
│   │   ├── fitness_pretrain_train.jsonl      # 47 samples
│   │   ├── fitness_pretrain_eval.jsonl       # 6 samples
│   │   ├── fitness_sft_train.jsonl           # 108 Q&A pairs
│   │   └── fitness_sft_eval.jsonl            # 13 Q&A pairs
│   │
│   └── examples/                  # Sample data & schemas
│
├── scripts/                       # 🛠️ Automation Scripts
│   ├── data_collection/           # ✅ MotleyCrew Agents
│   │   ├── motley_data_crew.py           # Orchestrator
│   │   ├── wikipedia_scraper_tool.py     # Wikipedia agent
│   │   ├── pubmed_scraper_tool.py        # PubMed agent
│   │   ├── usda_scraper_tool.py          # USDA agent
│   │   ├── forums_scraper_tool.py        # Forums agent
│   │   ├── data_validator.py             # Validation pipeline
│   │   └── test_collection.py            # Test suite
│   │
│   ├── training/                  # Training scripts
│   │   └── train_fitness_llm.py  # Main training script
│   │
│   └── evaluation/                # Evaluation scripts
│       └── eval_model.py         # Model evaluation
│
├── configs/                       # ⚙️ Configuration Files
│   ├── training/
│   │   ├── fitness_pretrain_config.yaml     # ✅ Updated for real data
│   │   └── fitness_sft_config.yaml          # ✅ Updated for real data
│   └── inference/
│       └── fitness_inference_config.yaml
│
├── api/                           # 🌐 API Server
│   ├── server/
│   │   └── fitness_api.py        # FastAPI server (OpenAI-compatible)
│   └── client/                    # Client libraries
│
├── models/                        # 💾 Model Checkpoints
│   ├── checkpoints/pretrain/     # Pretraining checkpoints
│   ├── finetuned/sft/            # SFT checkpoints
│   └── production/               # Production models
│
├── docs/                          # 📚 Documentation
│   ├── PHASE1_VALIDATION_COMPLETE.md
│   ├── PHASE2_DATA_COLLECTION_COMPLETE.md
│   └── PHASE2B_TEST_COLLECTION_COMPLETE.md
│
├── requirements-reddyllm.txt     # Python dependencies
├── .gitignore                    # Git ignore rules
└── README.md                     # This file
```

**Key Files**:
- ✅ **174 training samples** in `data/processed/` (production-ready)
- ✅ **7 working scrapers** in `scripts/data_collection/`
- ✅ **Updated configs** pointing to real data
- ✅ **Complete documentation** of Phases 1, 2A, 2B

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

### Phase 1 Validation Results (CPU)
| Metric | Result | Status |
|--------|--------|--------|
| Training Pipeline | Working | ✅ |
| Sample Training (10 samples) | Complete | ✅ |
| Model Save/Load | Working | ✅ |
| Inference | Working | ✅ |
| API Server | Ready | ✅ |

### Phase 2B Data Collection Results
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| Total Samples | 50+ | 174 | ✅ **Exceeded** |
| Wikipedia Articles | 5 | 5 | ✅ |
| PubMed Abstracts | 10 | 30 | ✅ **3x** |
| USDA Foods | 10 | 20 | ✅ **2x** |
| Forum Q&A Pairs | 50-100 | 121 | ✅ **Exceeded** |
| Data Quality | Valid | 99% (174/176) | ✅ |

### Production Targets (After GPU Training)
| Metric | Target | Current |
|--------|--------|---------|
| Exercise Knowledge Accuracy | >90% | TBD |
| Nutrition Advice Quality | >85% | TBD |
| Response Relevance (BLEU) | >0.6 | TBD |
| Safety Score | >95% | TBD |
| Inference Speed (CPU) | <100ms | TBD |
| Model Size (Quantized) | <50MB | TBD |

---

## 🛠️ Development Roadmap

### ✅ Phase 1: Foundation & Validation (COMPLETE)
**Duration**: 3 hours | **Status**: ✅ Complete
- [x] Project setup and architecture
- [x] MiniMind model integration
- [x] Training scripts (pretrain + SFT)
- [x] Data preparation pipeline
- [x] API server template (FastAPI)
- [x] Sample training validation (10 samples)
- [x] Inference testing

**Deliverables**: Working training pipeline, validated end-to-end on CPU

---

### ✅ Phase 2A: Data Collection Infrastructure (COMPLETE)
**Duration**: 2 hours | **Status**: ✅ Complete
- [x] MotleyCrew multi-agent system setup
- [x] 5 specialized scraper agents created:
  - [x] Wikipedia scraper (70+ topics)
  - [x] ExRx exercise scraper (blocked - needs alternative)
  - [x] PubMed research scraper (NCBI API)
  - [x] USDA nutrition scraper (FoodData API)
  - [x] Forums scraper (Reddit fitness FAQs)
- [x] Data validation pipeline
- [x] Orchestration system (motley_data_crew.py)

**Deliverables**: Automated data collection system, 4/5 scrapers operational

---

### ✅ Phase 2B: Test Collection & Validation (COMPLETE)
**Duration**: 30 minutes | **Status**: ✅ Complete
- [x] Test collection suite (test_collection.py)
- [x] Collect small samples from all sources
- [x] Data validation and deduplication
- [x] Train/eval splitting (90/10)
- [x] Training config updates
- [x] **Result**: 174 validated samples ready for training

**Deliverables**: Production-ready dataset (53 pretrain + 121 SFT samples)

---

### 🚀 Phase 3: GPU Training (NEXT - Ready to Start)
**Estimated Duration**: 2-3 hours | **Status**: 🔄 Ready
- [ ] Rent GPU instance (Vast.ai recommended)
- [ ] Run pretraining (3 epochs on 53 samples)
- [ ] Run supervised fine-tuning (5 epochs on 121 Q&A)
- [ ] Evaluate model performance
- [ ] Save production checkpoint
- [ ] API inference testing

**Prerequisites**: All complete ✅ | **Blocking Issues**: None

---

### Phase 4: Production Deployment
**Status**: 📋 Planned
- [ ] Mobile optimization (GGUF conversion)
- [ ] Full data collection (1K-2K samples)
- [ ] Retrain with full dataset
- [ ] API authentication & rate limiting
- [ ] Web UI for testing
- [ ] Deploy to cloud (Vercel/Railway)

---

### Phase 5: Advanced Features
**Status**: 📋 Future
- [ ] RLHF for response quality
- [ ] Multi-modal support (images/videos)
- [ ] Integration with wearables (Apple Health, etc.)
- [ ] Real-time workout tracking
- [ ] Personalization engine
- [ ] Multi-language support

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
- **MotleyCrew**: Multi-agent orchestration ([github.com/MotleyAI/motleycrew](https://github.com/MotleyAI/motleycrew))
- **llama.cpp**: Mobile inference ([github.com/ggerganov/llama.cpp](https://github.com/ggerganov/llama.cpp))
- **Hugging Face**: Training frameworks and transformers
- **Wikipedia, PubMed, USDA**: Open data sources
- **Reddit fitness communities**: r/Fitness, r/bodyweightfitness, r/gainit, r/loseit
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

---

## 🎯 Current Status

**Project Phase**: Phase 2B Complete ✅ | Ready for Phase 3 (GPU Training)

**Latest Achievements**:
- ✅ 174 real fitness samples collected and validated
- ✅ MotleyCrew multi-agent system operational (4/5 scrapers working)
- ✅ Production-ready train/eval splits created
- ✅ Training configs updated to use real data
- ✅ End-to-end pipeline validated

**What Works Right Now**:
- Automated data collection from Wikipedia, PubMed, USDA, Reddit
- Data validation and deduplication
- Training pipeline (tested on CPU with sample data)
- OpenAI-compatible API server

**Next Milestone**: Train the first production fitness LLM on GPU (Phase 3)

**Timeline**:
- Phase 1 (Foundation): ✅ Complete (Oct 15, 2025)
- Phase 2A (Data Infrastructure): ✅ Complete (Oct 16, 2025)
- Phase 2B (Test Collection): ✅ Complete (Oct 16, 2025)
- Phase 3 (GPU Training): 🔄 Ready to start

---

**Built with 💪 by [Akhil Reddy Danda](https://github.com/DandaAkhilReddy)**

*Making AI-powered fitness coaching accessible to everyone*

**Last Updated**: October 16, 2025
