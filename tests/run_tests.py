#!/usr/bin/env python3
"""Kept so older commands still work. Runs the main app's tests, or the beta's with APP=pixel_beta.html.

Use these directly:   python3 tests/run_main_tests.py         (Pixel_Art_App.html)
                      python3 tests/run_pixel_beta_tests.py   (pixel_beta.html)
"""
import os, runpy

beta = 'beta' in os.environ.get('APP', '')
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'run_pixel_beta_tests.py' if beta else 'run_main_tests.py'), run_name='__main__')
