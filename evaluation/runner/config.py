from pathlib import Path

from pydantic import Field, SecretStr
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
    # hide_input_in_errors keeps a refused key out of error messages.
    model_config = SettingsConfigDict(
        env_prefix="EVALUATION_", hide_input_in_errors=True
    )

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

    # The command that starts the paid runs in their order keeps its output in a
    # folder of this name inside runs_directory. A name and not a path, because the
    # search for the keys reads only what is inside.
    run_in_order_folder: str = Field(default="run_in_order", pattern=r"^[\w-]+$")

    # How long that command sleeps between two looks for the file that ends a
    # wait, in seconds.
    wait_look_seconds: float = Field(default=5, gt=0)

    # The longest time for one question, in seconds. It is only a last net:
    # the agent ends an answer by itself when no event comes for
    # POC_ANSWER_WAIT_SECONDS. So it is far above what an answer needs. Inspect
    # takes whole seconds, and gives the scoring of a question half of it.
    question_time_limit_seconds: int = Field(default=1800, gt=0)

    # The longest time, in seconds, to wait for the version of the runtime.
    # The agent module has no limit for this call, so a runtime that hangs
    # would hold the run for ever.
    runtime_version_wait_seconds: float = Field(default=30, gt=0)

    # The model that scores the answers, with the name of the provider in front,
    # as Inspect names a model. One run has one judge.
    judge_model_name: str = "anthropic/claude-sonnet-5-6"
    judge_provider_address: str = "https://api.anthropic.com"

    # A key of its own, so that the judge can be paid from another account than
    # the agent. SecretStr keeps it out of printed settings.
    judge_api_key: SecretStr | None = None

    # The limit covers the thinking of the judge and its reply together. The
    # check of the expected answers of 2026-12-24 ran with this value, and with
    # the retries and the connections below.
    judge_max_output_tokens: int = Field(default=8000, gt=0)

    # How often Inspect sends a request again that failed for a passing reason,
    # such as a full provider. The package of the provider tries up to three
    # times inside each of these tries.
    judge_max_retries: int = Field(default=3, ge=0)

    # The longest time for one try of one request, in whole seconds. It does not
    # bound the scoring of a question. For that, Inspect gives half of
    # question_time_limit_seconds to all scorers together: first the request for
    # correctness, and then one for each fact, which wait for each other when
    # there are more facts than connections. So when the provider hangs, the
    # tries can use up that time, and the question then ends with an error.
    judge_try_time_limit_seconds: int = Field(default=180, gt=0)

    # How many requests to the judge may be open at once.
    judge_max_connections: int = Field(default=8, gt=0)

    # Whose prices a run is priced with: the name of a provider in the price list
    # of genai-prices. It holds for the agent and for the judges. One model can
    # have another price at another provider that sells it.
    price_list_provider: str = "anthropic"
