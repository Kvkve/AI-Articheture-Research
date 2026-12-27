# The judge: the model that scores the answers. It is asked through the provider
# class of Inspect, and not through the agent of the product.
import os
from collections.abc import Awaitable, Callable
from typing import Any

# Comes with the package anthropic, which is pinned. The middleware below hands
# that package its own type back.
import httpx2
from anthropic import APIRequest, AsyncAPIResponse, AsyncCallNext
from inspect_ai.model import GenerateConfig, Model, get_model

from runner.config import EvaluationSettings

# Inspect and the package of the provider read these two when a judge is made.
# The first would be sent in the place of the key of the judge, and the second
# can change any header.
VARIABLES_THAT_CHANGE_THE_JUDGE = ("ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_CUSTOM_HEADERS")

KEY_REMOVED = "[key removed]"

# They describe the body as the provider sent it, and not the changed one.
HEADERS_OF_THE_OLD_BODY = ("content-encoding", "content-length", "transfer-encoding")


class NoJudgeKeyError(Exception):
    """The key of the judge is not set."""


# What the package anthropic calls for each try of a request. Its own name for
# this type leaves out the plain reply, which the package takes too.
type Middleware = Callable[
    [APIRequest, AsyncCallNext], Awaitable[AsyncAPIResponse[Any] | httpx2.Response]
]


def remove_key_from_errors(key: str) -> Middleware:
    # A provider may repeat the key in the text of an error, and Inspect writes
    # that text into its log, into its trace file and on the screen.
    #
    # Not covered: the key in another form, such as only its last characters; a
    # reply with no error, such as one with the status 200, which passes
    # unchanged; and the header "request-id", of which Inspect records one copy in
    # its log before this runs. Keys that expire soon are the cover for those.
    async def remove_key(
        request: APIRequest, call_next: AsyncCallNext
    ) -> AsyncAPIResponse[Any] | httpx2.Response:
        answer = await call_next(request)
        reply = answer.http_response
        if reply.is_success:
            return answer
        body = await reply.aread()
        # The other headers stay, because they say when to try again. The package
        # puts the header "request-id" into the text of its error.
        headers = [
            (name, value.replace(key, KEY_REMOVED))
            for name, value in reply.headers.multi_items()
            if name.lower() not in HEADERS_OF_THE_OLD_BODY
        ]
        return httpx2.Response(
            reply.status_code,
            headers=headers,
            content=body.replace(key.encode(), KEY_REMOVED.encode()),
            request=reply.request,
        )

    return remove_key


def print_judge(settings: EvaluationSettings) -> None:
    # Before the first request, so that a person can still stop the command.
    print(f"Judge: {settings.judge_model_name}")
    print(
        f"Address of the judge's provider: {settings.judge_provider_address}",
        flush=True,
    )


def make_judge(settings: EvaluationSettings) -> Model:
    if settings.judge_api_key is None:
        raise NoJudgeKeyError(
            "No key for the judge is set. Set EVALUATION_JUDGE_API_KEY."
        )
    for name in VARIABLES_THAT_CHANGE_THE_JUDGE:
        os.environ.pop(name, None)
    key = settings.judge_api_key.get_secret_value()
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
        api_key=key,
        # An argument of the package anthropic. A judge of another provider
        # would need a way of its own.
        middleware=[remove_key_from_errors(key)],
        # Always one whole answer. Inspect would ask for a stream by itself from
        # a certain limit of output tokens. An error inside a stream comes after
        # the status 200, so the key in it would pass the middleware.
        streaming=False,
        # Inspect would keep the model, with its key, for the next call.
        memoize=False,
    )
