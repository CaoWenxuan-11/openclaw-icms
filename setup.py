#!/usr/bin/env python3
"""
OpenClaw ICMS - Intelligent Context Management System
Setup script
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="openclaw-icms",
    version="1.0.1",
    author="Cao Wenxuan",
    author_email="caowenxuan@shhxhnet.com",
    description="Intelligent Context Management System for OpenClaw",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/CaoWenxuan-11/openclaw-icms",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "watchdog>=2.0.0",
    ],
    entry_points={
        "console_scripts": [
            "icms=icms.cli:main",
        ],
    },
)
