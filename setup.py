from setuptools import setup, find_packages

with open("requirements.txt") as f:
	install_requires = f.read().strip().split("\n")

# get version from __version__ variable in lipad_hermosa/__init__.py
from lipad_hermosa import __version__ as version

setup(
	name="lipad_hermosa",
	version=version,
	description="ERPNext customization for Lipad Hermosa",
	author="Anthony Emmanuel",
	author_email="hackacehuawei@gmail.com",
	packages=find_packages(),
	zip_safe=False,
	include_package_data=True,
	install_requires=install_requires
)
