from setuptools import setup, find_packages

setup(
    name="stratsolve",
    version="0.1.0",
    description="Game theory payoff matrix solver for the terminal",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="Nova",
    url="https://github.com/novaoc/stratsolve",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.9",
    entry_points={
        "console_scripts": [
            "stratsolve=stratsolve.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Education",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Topic :: Scientific/Engineering :: Mathematics",
    ],
    keywords="game-theory nash-equilibrium payoff-matrix solver",
)
