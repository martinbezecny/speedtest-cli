#!/usr/bin/env python
# -*- coding: utf-8 -*-
# Copyright 2012 Matt Martz
# All Rights Reserved.
#
#    Licensed under the Apache License, Version 2.0 (the "License"); you may
#    not use this file except in compliance with the License. You may obtain
#    a copy of the License at
#
#         http://www.apache.org/licenses/LICENSE-2.0
#
#    Unless required by applicable law or agreed to in writing, software
#    distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
#    WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
#    License for the specific language governing permissions and limitations
#    under the License.

import os
import re
from io import open

from setuptools import setup

here = os.path.abspath(os.path.dirname(__file__))


def read_source(filename):
    with open(os.path.join(here, filename), encoding='utf-8') as stream:
        return stream.read()


def find_version():
    """Read the CLI version without importing the module during builds."""
    match = re.search(r"^__version__ = '([^']+)'", read_source('speedtest.py'),
                      re.MULTILINE)
    if not match:
        raise RuntimeError('Unable to find version string.')
    return match.group(1)


setup(
    name='speedtest-cli',
    version=find_version(),
    description=('Command line interface for testing internet bandwidth using '
                 'speedtest.net'),
    long_description=read_source('README.rst'),
    long_description_content_type='text/x-rst',
    project_urls={
        'Issues': 'https://github.com/martinbezecny/speedtest-cli/issues',
        'Releases': 'https://github.com/martinbezecny/speedtest-cli/releases',
    },
    keywords='speedtest speedtest.net',
    author='Matt Martz',
    author_email='matt@sivel.net',
    url='https://github.com/martinbezecny/speedtest-cli',
    license='Apache-2.0',
    py_modules=['speedtest'],
    entry_points={
        'console_scripts': [
            'speedtest=speedtest:main',
            'speedtest-cli=speedtest:main'
        ]
    },
    classifiers=[
        'Development Status :: 5 - Production/Stable',
        'Programming Language :: Python',
        'Environment :: Console',
        'Operating System :: OS Independent',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Programming Language :: Python :: 3.13',
        'Programming Language :: Python :: 3.14',
    ]
)
