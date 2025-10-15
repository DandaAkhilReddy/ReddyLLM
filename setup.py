"""
ReddyLLM Setup Script
A fitness-domain fine-tuned LLM based on MiniMind architecture
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="reddyllm",
    version="0.1.0",
    author="ReddyFit Team",
    description="A lightweight LLM specialized for fitness, nutrition, and health coaching",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/reddyfit/reddyllm",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.10",
    install_requires=[
        "torch>=2.0.0",
        "transformers>=4.35.0",
        "peft>=0.7.0",
        "datasets>=2.14.0",
        "accelerate>=0.24.0",
    ],
    extras_require={
        "dev": ["pytest>=7.4.0", "black>=23.11.0", "flake8>=6.1.0"],
        "train": ["wandb>=0.16.0", "tensorboard>=2.15.0"],
        "api": ["fastapi>=0.104.0", "uvicorn>=0.24.0"],
    },
)
