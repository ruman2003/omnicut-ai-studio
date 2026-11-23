from setuptools import setup, find_packages

setup(
    name="omnicut-ai-studio",
    version="1.0.0",
    description="0.001% Autonomous Multi-Genre Viral Clipping & AI Editorial Studio",
    author="OmniCut Studio Engineering",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "opencv-python",
        "Pillow",
        "numpy",
        "SQLAlchemy",
        "requests",
        "python-dotenv",
        "yt-dlp",
        "fastapi",
        "uvicorn",
        "pydantic"
    ],
    extras_require={
        "test": ["pytest", "pytest-timeout"],
        "speech": ["openai-whisper"]
    },
    entry_points={
        "console_scripts": [
            "omnicut=omnicut.cli:main",
        ],
    },
)
