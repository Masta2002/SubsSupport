from os.path import isfile, join
from re import search
from setuptools import find_packages, setup
import setup_translate

pkg = 'Extensions.SubsSupport'
with open('SubsSupport/__init__.py', encoding='utf-8') as f:
    version = search(r'__version__ = "([^"]+)"', f.read()).group(1)  # The version is only kept there.

subpackages = [x for x in find_packages('SubsSupport') if isfile(join('SubsSupport', *x.split('.'), '__init__.py'))]
setup(name='enigma2-plugin-extensions-subssupport',
       version=version,
       description="Search, download and show external subtitles",
       package_dir={pkg: 'SubsSupport'},
       packages=[pkg] + [f'{pkg}.{x}' for x in subpackages],
       package_data={pkg: ['*.png', '*.xml', 'colors.txt', 'img/*.png', 'img/countries/*.png', 'seekers/*/*.png', 'locale/*/LC_MESSAGES/*.mo']},
       cmdclass=setup_translate.cmdclass,  # for translation
      )
