from setuptools import find_packages, setup

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [
        line.strip()
        for line in fh
        if line.strip()
        and not line.startswith("#")
        and not line.startswith("pytest")
        and not line.startswith("black")
        and not line.startswith("flake8")
        and not line.startswith("mypy")
    ]

setup(
    name="mediahub-downloader",
    version="3.0.0",
    author="Darshan Kachare",
    author_email="",
    description="Free, fast, open-source media downloader (CLI + Web + Desktop)",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/dsk-dev-ai/mediahub-downloader",
    project_urls={
        "Bug Tracker": "https://github.com/dsk-dev-ai/mediahub-downloader/issues",
        "Source Code": "https://github.com/dsk-dev-ai/mediahub-downloader",
        "Support": "https://ko-fi.com/dskdev",
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Multimedia :: Video",
        "Topic :: Internet :: WWW/HTTP",
    ],
    packages=find_packages(),
    include_package_data=True,
    package_data={
        "mediahub.web": ["*.html", "css/*.css", "js/*.js", "*.svg"],
    },
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "mediahub=mediahub.cli:main",
            "mediahub-launcher=mediahub.launcher:main",
        ],
    },
    python_requires=">=3.9",
)
