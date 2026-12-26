# The prompts are those of the dataset, with not one character changed. Its
# source is in docs/sources.md.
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
    ],
)
def test_a_prompt_is_unchanged(file_name: str, check_sum: str) -> None:
    content = (PROMPTS_FOLDER / file_name).read_bytes()

    assert hashlib.sha256(content).hexdigest() == check_sum


def test_the_notice_of_the_dataset_is_next_to_the_prompts() -> None:
    notice = PROMPTS_FOLDER / "LICENSE-EnterpriseRAG-Bench.txt"

    assert "Copyright (c) 2026 Onyx" in notice.read_text(encoding="utf-8")
