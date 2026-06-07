from setuptools import setup, find_packages

setup(
    packages=find_packages(where="."),
    package_dir={"": "."},  # This tells setuptools to look in the current dir
)

