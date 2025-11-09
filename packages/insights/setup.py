from setuptools import setup, find_packages

setup(
    name="lira-insights",
    version="0.1.0",
    description="LIRA Insights provider wrapper for OpenAI GPT",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    install_requires=[
        "openai>=1.3.0",
    ],
    python_requires=">=3.10",
)

