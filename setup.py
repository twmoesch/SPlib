from setuptools import setup
import numpy

setup(
    name='SPlib',
    version='0.1.0',
    author='Thomas Moesch',
    author_email='thomas.moesch@tu-dresden.de',
    maintainer='Thomas Moesch',
    maintainer_email='thomas.moesch@tu-dresden.de',
    description='Library for screw machine profiles',
    long_description='Generates SRM, Cycloid and Quimby profiles based on given geometry parameters and allows to visualize and export them as .txt, .dat, and .sldcrv fileformat',
    keywords=['Screw Lobe Profiles', 'SRM-A', 'Cycloid', 'Quimby', 'Solidworks', 'SCORG'],
    license='MIT',
    packages=['core'],
    include_dirs=[numpy.get_include()],
    package_dir = {'core':'core',},
    python_requires='>=3.10',
)