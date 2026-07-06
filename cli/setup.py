"""Package setup for llm-quickstart CLI."""

from setuptools import setup, find_packages

setup(
    name="llm-quickstart",
    version="0.1.0",
    description="One-click setup and run for popular LLM open-source projects",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/example/llm-quickstart",
    author="LLM Quickstart Contributors",
    license="MIT",
    packages=find_packages(),
    include_package_data=True,
    python_requires=">=3.10",
    install_requires=[
        "click>=8.0",
        "rich>=13.0",
        "psutil>=5.9",
        "requests>=2.31",
    ],
    entry_points={
        "console_scripts": [
            "llm-quickstart=llm_quickstart.main:cli",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
)
