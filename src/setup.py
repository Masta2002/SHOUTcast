from re import search
from setuptools import setup
import setup_translate

pkg = 'Extensions.SHOUTcast'
with open('SHOUTcast/__init__.py', encoding='utf-8') as f:
    version = search(r'__version__ = "([^"]+)"', f.read()).group(1)  # The version is only kept there.

setup(name='enigma2-plugin-extensions-shoutcast',
       version=version,
       description='A client to listen and record SHOUTcast internet radio',
       package_dir={pkg: 'SHOUTcast'},
       packages=[pkg],
       package_data={pkg: ['*.png', '*.xml', 'locale/*/LC_MESSAGES/*.mo', 'maintainer.info', 'favorites']},
       cmdclass=setup_translate.cmdclass,  # for translation
      )
