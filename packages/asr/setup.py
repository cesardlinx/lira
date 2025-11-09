from setuptools import setup, find_packages

setup(
    name="lira-asr",
    version="0.1.0",
    description="LIRA ASR provider wrapper for Deepgram",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    install_requires=[
        "deepgram-sdk>=3.2.0",
    ],
    python_requires=">=3.10",
)

