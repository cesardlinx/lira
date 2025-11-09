from setuptools import setup, find_packages

setup(
    name="lira-shared",
    version="0.1.0",
    description="LIRA Shared models and types",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    install_requires=[
        "pydantic>=2.5.0",
    ],
    python_requires=">=3.10",
)

