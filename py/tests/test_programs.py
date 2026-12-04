import re

import pytest
from playwright.sync_api import Page, expect

from helpers.data import create_program_ui

pytestmark = pytest.mark.smoke


def test_c9075739_create_and_persist_a_qa_program(page: Page):
    identifier = create_program_ui(page, "Program")
    assert re.fullmatch(r"QA_AUTO_\d+_Program", identifier)
