from setuptools import setup, find_packages

setup(
    name="vaani-sdk",
    version="1.0.0",
    description="Canonical Python Client SDK for the Vaani Voice Platform",
    packages=find_packages(),
    install_requires=[
        "httpx>=0.20.0",
    ],
    python_requires=">=3.8",
)
