from setuptools import setup, find_packages

setup(
    name="lira-insights",
    version="0.2.0",
    description="LIRA Insights provider wrapper for OpenAI GPT with questions extraction",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    install_requires=[
        "openai>=1.12.0",
    ],
    extras_require={
        "test": [
            "pytest>=7.4.0",
            "pytest-mock>=3.12.0",
        ],
    },
    python_requires=">=3.10",
)

