"""
Setup script per Karaoke Player
"""

from setuptools import setup, find_packages
import os

# Leggi README
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# Leggi requirements
with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="karaoke-player",
    version="1.0.0",
    author="Francesco Cirillo",
    description="Un karaoke player completo in Python con supporto per file .ktw personalizzati",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/tuousername/karaoke-player",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Multimedia :: Sound/Audio :: Players",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "karaoke=karaoke_player.cli:main",
        ],
    },
    include_package_data=True,
)
