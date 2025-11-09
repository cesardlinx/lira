from setuptools import find_packages, setup

setup(
    name="lira-asr",
    version="0.2.0",
    description="LIRA ASR provider wrapper for Deepgram with multi-language support",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    install_requires=[
        "deepgram-sdk>=3.2.0",
    ],
    extras_require={
        "test": [
            "pytest>=7.0.0",
            "pytest-mock>=3.10.0",
        ],
    },
    python_requires=">=3.10",
)
