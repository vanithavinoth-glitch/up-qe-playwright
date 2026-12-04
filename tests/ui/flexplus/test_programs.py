import re

import allure
import pytest

from framework.pages.programs_page import ProgramsPage

pytestmark = [pytest.mark.asyncio(loop_scope="session"), pytest.mark.smoke]


@allure.feature("FlexPlus Programs")
class TestPrograms:
    @pytest.mark.testrail("C9075739")
    async def test_create_and_persist_a_qa_program(self, page):
        identifier = await ProgramsPage(page).create_program("Program")
        assert re.fullmatch(r"QA_AUTO_\d+_Program", identifier)
