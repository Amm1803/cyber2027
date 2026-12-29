"""Shared by all the homework tests: the --student option.

It lives here, once, so that `pytest` also works on several homework folders together.
"""
import os


def pytest_addoption(parser):
    parser.addoption("--student", default=os.environ.get("STUDENT", ""),
                     help="student code, for example: --student student05")
