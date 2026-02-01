from setuptools import setup, find_packages

setup(
    name="indian-stock-analyzer",
    version="0.1.0",
    description="A Python application for analyzing Indian stock market data",
    packages=find_packages(),
    install_requires=[
        "requests>=2.31.0",
        "pydantic>=2.0.0",
        "hypothesis>=6.82.0",
        "pyyaml>=6.0",
        "pandas>=2.0.0",
        "numpy>=1.24.0",
        "pytest>=7.4.0",
    ],
    python_requires=">=3.8",
)