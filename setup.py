from setuptools import Extension, find_packages, setup
import sys, shutil, os, glob, subprocess
import numpy

setup(
    name='splib',
    version='1.0.1',
    description='Library for screw profiles', 
    license='MIT',
    packages=['core'],
    include_dirs=[numpy.get_include()],
    package_dir = {'core':'core',},
    python_requires='>=3.6',
)