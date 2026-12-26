# The judge: the model that scores the answers. It is asked through the provider
# class of Inspect, and not through the agent of the product.
import os

from inspect_ai.model import GenerateConfig, Model, get_model

from runner.config import EvaluationSettings

# Inspect and the package of the provider read these two when a judge is made.
# The first would be sent in the place of the key of the judge, and the second
# can change any header.
VARIABLES_THAT_CHANGE_THE_JUDGE = ("ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_CUSTOM_HEADERS")


class NoJudgeKeyError(Exception):
    """The key of the judge is not set."""


def make_judge(settings: EvaluationSettings) -> Model:
    if settings.judge_api_key is None:
        raise NoJudgeKeyError(
            "No key for the judge is set. Set EVALUATION_JUDGE_API_KEY, "
            "or leave the scores of the judge out with --no-judge."
        )
    for name in VARIABLES_THAT_CHANGE_THE_JUDGE:
        os.environ.pop(name, None)
    return get_model(
        settings.judge_model_name,
        # Nothing is said about thinking, so the model thinks as it does by
        # default. It did so too in the check of the expected answers.
        config=GenerateConfig(
            max_tokens=settings.judge_max_output_tokens,
            max_retries=settings.judge_max_retries,
            attempt_timeout=settings.judge_try_time_limit_seconds,
            max_connections=settings.judge_max_connections,
            # A kept reply would hide that a judge can change its verdict.
            cache=False,
            # Inspect would ask the provider to keep each prompt, which costs
            # more, and no prompt is sent twice.
            cache_prompt=False,
        ),
        base_url=settings.judge_provider_address,
        api_key=settings.judge_api_key.get_secret_value(),
        # Inspect would keep the model, with its key, for the next call.
        memoize=False,
    )
