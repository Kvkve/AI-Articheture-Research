from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Worked out from this file's place, as in backend/app/config.py, so that the
# command finds the same files wherever it is started.
EVALUATION_FOLDER = Path(__file__).resolve().parent.parent
REPOSITORY_FOLDER = EVALUATION_FOLDER.parent


class EvaluationSettings(BaseSettings):
    # What the evaluation needs of its own. The settings of the agent are those
    # of the product, in backend/app/config.py, so that a run measures the
    # product as it is set. Every field is read from an environment variable
    # named EVALUATION_ plus the field name in capitals.
    model_config = SettingsConfigDict(env_prefix="EVALUATION_")

    # One question for each line, in the form of EnterpriseRAG-Bench.
    questions_file: Path = (
        REPOSITORY_FOLDER / "test_documents" / "chosen_questions.jsonl"
    )

    # The logs of Inspect, one file for each run. Git ignores the folder: a
    # log holds the questions, the answers and the address of the provider.
    log_directory: Path = EVALUATION_FOLDER / "logs"

    # Each run makes a folder of its own in here for the session files of its
    # conversations. So they do not mix with the conversations of the product.
    runs_directory: Path = EVALUATION_FOLDER / "runs"

    # The longest time for one question, in seconds. It is only a last net:
    # the agent ends an answer by itself when no event comes for
    # POC_ANSWER_WAIT_SECONDS. So it is far above what an answer needs. Inspect
    # takes whole seconds, and gives the scoring of a question half of it.
    question_time_limit_seconds: int = Field(default=1800, gt=0)

    # The longest time, in seconds, to wait for the version of the runtime.
    # The agent module has no limit for this call, so a runtime that hangs
    # would hold the run for ever.
    runtime_version_wait_seconds: float = Field(default=30, gt=0)
