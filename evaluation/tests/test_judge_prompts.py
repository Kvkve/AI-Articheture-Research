# The prompts are those of the dataset and of the grader of SimpleQA, with not one
# character changed. Their sources are in docs/sources.md.
import hashlib

import pytest

from runner.scorers import PROMPTS_FOLDER


@pytest.mark.parametrize(
    ("file_name", "check_sum"),
    [
        (
            "correctness.txt",
            "4d6576199462e8c919837430d1e4a2fd73465294761d833185ba7c5ab29ca633",
        ),
        (
            "one_fact.txt",
            "1ad236930950fa8445b9728a47f1dc755c893dc26a2c6e3e8072684f249b24ba",
        ),
        (
            "simpleqa_grader.txt",
            "6f92d8adf8875b4388a396c7155e179533f32db6f8f349f39bae40aabffb1b00",
        ),
        (
            "simpleqa_instructions.txt",
            "ac7b668a5cf444d0b91bb0f3c173d48672df2224988ae546d4dea3dd3db7daf7",
        ),
    ],
)
def test_a_prompt_is_unchanged(file_name: str, check_sum: str) -> None:
    content = (PROMPTS_FOLDER / file_name).read_bytes()

    assert hashlib.sha256(content).hexdigest() == check_sum


def test_the_notice_of_the_dataset_is_next_to_the_prompts() -> None:
    notice = PROMPTS_FOLDER / "LICENSE-EnterpriseRAG-Bench.txt"

    assert "Copyright (c) 2026 Onyx" in notice.read_text(encoding="utf-8")


def test_both_notices_of_the_grader_of_simpleqa_are_next_to_it() -> None:
    notice = (PROMPTS_FOLDER / "LICENSE-SimpleQA.txt").read_text(encoding="utf-8")

    assert "Copyright (c) 2024 OpenAI" in notice
    assert "Copyright (c) 2024 UK AI Security Institute" in notice
