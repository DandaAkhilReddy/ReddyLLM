"""
Create sample fitness training data for testing the pipeline
"""

import json
import os

# Sample pretraining data (fitness knowledge corpus)
pretrain_samples = [
    {
        "text": "Progressive overload is a fundamental principle of strength training that involves gradually increasing the weight, frequency, or number of repetitions in your strength training routine. This gradual increase helps muscles build strength and size over time. Without progressive overload, muscles adapt to the current stimulus and stop growing.",
        "source": "training_methodology",
        "category": "exercise_science"
    },
    {
        "text": "Protein is essential for muscle recovery and growth. The recommended daily intake for individuals engaging in regular strength training is approximately 1.6 to 2.2 grams of protein per kilogram of body weight. Good sources include lean meats, fish, eggs, dairy, legumes, and plant-based proteins.",
        "source": "nutrition_fundamentals",
        "category": "nutrition"
    },
    {
        "text": "The squat is a compound exercise that targets multiple muscle groups including the quadriceps, hamstrings, glutes, and core. Proper form involves keeping your chest up, back straight, and knees tracking over your toes. The movement should be controlled, with depth reaching at least parallel thighs to the ground.",
        "source": "exercise_technique",
        "category": "exercise_science"
    },
    {
        "text": "Rest and recovery are crucial components of any fitness program. Muscles grow and repair during rest periods, not during workouts. Aim for 7-9 hours of sleep per night and allow at least 48 hours between training the same muscle groups intensively.",
        "source": "training_methodology",
        "category": "recovery"
    },
    {
        "text": "Cardiovascular exercise improves heart health, increases endurance, and aids in fat loss. The American Heart Association recommends at least 150 minutes of moderate-intensity or 75 minutes of vigorous-intensity aerobic activity per week for adults.",
        "source": "health_guidelines",
        "category": "cardio"
    },
    {
        "text": "Proper hydration is essential for optimal performance and recovery. During exercise, aim to drink water before, during, and after your workout. A general guideline is to drink 17-20 ounces of water 2-3 hours before exercising and 7-10 ounces every 10-20 minutes during exercise.",
        "source": "sports_science",
        "category": "nutrition"
    },
    {
        "text": "Compound exercises like squats, deadlifts, bench press, and pull-ups are more efficient for building overall strength and muscle mass compared to isolation exercises. They engage multiple muscle groups simultaneously and allow you to lift heavier weights.",
        "source": "training_methodology",
        "category": "exercise_science"
    },
    {
        "text": "Flexibility and mobility work helps prevent injuries and improves exercise performance. Dynamic stretching is best performed before workouts to warm up muscles, while static stretching is more effective after workouts when muscles are warm.",
        "source": "injury_prevention",
        "category": "flexibility"
    },
    {
        "text": "The core muscles include not just the abs but also the obliques, lower back, and hip muscles. A strong core improves balance, stability, and power transfer in all movements. Include exercises like planks, dead bugs, and anti-rotation exercises in your routine.",
        "source": "anatomy_physiology",
        "category": "core_training"
    },
    {
        "text": "For fat loss, creating a caloric deficit through a combination of diet and exercise is essential. A sustainable deficit of 300-500 calories per day typically results in healthy fat loss of 0.5-1 pound per week. Extreme caloric restriction can lead to muscle loss and metabolic adaptation.",
        "source": "nutrition_fundamentals",
        "category": "fat_loss"
    }
]

# Sample instruction tuning data (Q&A pairs)
sft_samples = [
    {
        "conversations": [
            {"content": "How many days per week should I work out as a beginner?"},
            {"content": "As a beginner, I recommend starting with 3-4 workout days per week. This frequency allows your body to adapt to the new stimulus while providing adequate rest for recovery. You might structure it as:\n\n- 3 days: Full-body workouts on Monday, Wednesday, Friday\n- 4 days: Upper/Lower split (Upper Monday, Lower Tuesday, Upper Thursday, Lower Friday)\n\nMake sure to include at least one full rest day between sessions initially. As you progress and your recovery improves, you can gradually increase frequency."}
        ]
    },
    {
        "conversations": [
            {"content": "What's the best way to lose belly fat?"},
            {"content": "Unfortunately, you cannot spot-reduce fat from specific areas like the belly. Fat loss occurs throughout the body based on your genetics and hormones. The most effective approach includes:\n\n1. **Caloric Deficit**: Consume slightly fewer calories than you burn (300-500 calorie deficit)\n2. **Strength Training**: Build muscle to increase metabolism (3-4x per week)\n3. **Cardio**: Add 150+ minutes of moderate cardio weekly\n4. **Nutrition**: Focus on whole foods, adequate protein (0.7-1g per lb bodyweight), and minimize processed foods\n5. **Sleep**: Aim for 7-9 hours nightly to regulate hunger hormones\n6. **Stress Management**: High cortisol can promote abdominal fat storage\n\nBe patient - healthy fat loss is typically 0.5-1 lb per week."}
        ]
    },
    {
        "conversations": [
            {"content": "Can you design a simple 3-day workout routine for me?"},
            {"content": "Here's an effective 3-day full-body workout routine:\n\n**Day 1 (Monday):**\n- Squats: 3 sets x 8-10 reps\n- Bench Press: 3 sets x 8-10 reps\n- Bent-Over Rows: 3 sets x 10-12 reps\n- Plank: 3 sets x 30-60 seconds\n\n**Day 2 (Wednesday):**\n- Deadlifts: 3 sets x 6-8 reps\n- Overhead Press: 3 sets x 8-10 reps\n- Pull-ups (or Lat Pulldown): 3 sets x 8-12 reps\n- Russian Twists: 3 sets x 20 reps\n\n**Day 3 (Friday):**\n- Lunges: 3 sets x 10 reps each leg\n- Incline Dumbbell Press: 3 sets x 10-12 reps\n- Dumbbell Rows: 3 sets x 10-12 reps each arm\n- Bicycle Crunches: 3 sets x 15-20 reps\n\nRest 60-90 seconds between sets. Start with weights you can handle with good form and progressively add weight each week."}
        ]
    },
    {
        "conversations": [
            {"content": "How much protein do I need per day?"},
            {"content": "Protein needs depend on your goals and activity level:\n\n**For Muscle Building:**\n- 1.6-2.2g per kg of bodyweight (0.7-1g per lb)\n- Example: 180 lb person = 126-180g protein daily\n\n**For General Fitness:**\n- 1.2-1.6g per kg of bodyweight (0.5-0.7g per lb)\n\n**For Fat Loss:**\n- 1.8-2.4g per kg of bodyweight (0.8-1.1g per lb)\n- Higher protein helps preserve muscle mass during caloric deficit\n\n**Timing:** Distribute protein throughout the day (20-40g per meal) for optimal muscle protein synthesis. Post-workout protein within 2 hours supports recovery.\n\n**Sources:** Chicken, fish, lean beef, eggs, Greek yogurt, cottage cheese, legumes, tofu, protein powder."}
        ]
    },
    {
        "conversations": [
            {"content": "What should I eat before and after workouts?"},
            {"content": "**Pre-Workout (1-3 hours before):**\n\nGoals: Energy, prevent hunger, optimize performance\n\n- Carbs + Moderate Protein + Low Fat\n- Examples:\n  * Oatmeal with banana and protein powder\n  * Rice with grilled chicken\n  * Whole grain toast with peanut butter\n  * Greek yogurt with berries\n\n**Pre-Workout (30-60 min before):**\n- Quick-digesting carbs if needed\n- Banana, rice cake, or sports drink\n\n**Post-Workout (within 2 hours):**\n\nGoals: Muscle recovery, replenish glycogen, reduce soreness\n\n- Protein + Carbs\n- Examples:\n  * Protein shake with banana\n  * Chicken with sweet potato and vegetables\n  * Salmon with rice and greens\n  * Greek yogurt with granola and fruit\n\nTarget 20-40g protein and 30-60g carbs post-workout. Timing matters most for serious athletes; casual exercisers can focus on overall daily nutrition."}
        ]
    }
]

def create_sample_data():
    """Create sample training data files"""

    # Create directories
    os.makedirs("data/training", exist_ok=True)
    os.makedirs("data/evaluation", exist_ok=True)

    # Write pretraining data
    pretrain_file = "data/training/fitness_pretrain.jsonl"
    with open(pretrain_file, 'w', encoding='utf-8') as f:
        for sample in pretrain_samples:
            f.write(json.dumps(sample) + '\n')
    print(f"Created {pretrain_file} with {len(pretrain_samples)} samples")

    # Write SFT data
    sft_file = "data/training/fitness_sft.jsonl"
    with open(sft_file, 'w', encoding='utf-8') as f:
        for sample in sft_samples:
            f.write(json.dumps(sample) + '\n')
    print(f"Created {sft_file} with {len(sft_samples)} samples")

    # Create a small evaluation set (using first 2 samples from each)
    eval_pretrain_file = "data/evaluation/fitness_eval.jsonl"
    with open(eval_pretrain_file, 'w', encoding='utf-8') as f:
        for sample in pretrain_samples[:2]:
            f.write(json.dumps(sample) + '\n')
    print(f"Created {eval_pretrain_file} with 2 samples")

    print("\nSample data creation complete!")
    print("\nNext steps:")
    print("1. Train a tokenizer or use a pretrained one")
    print("2. Run: python scripts/training/train_fitness_llm.py --mode pretrain")
    print("3. Run: python scripts/training/train_fitness_llm.py --mode sft")

if __name__ == "__main__":
    create_sample_data()
