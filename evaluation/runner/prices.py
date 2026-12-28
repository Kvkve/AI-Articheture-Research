# The price of requests to a model, from the counts of their tokens. The prices
# come from the list inside the package genai-prices. The part of that package
# that fetches newer prices is never started, so no connection is opened, and one
# log gets the same price every time.
from datetime import datetime
from typing import Any

import pandas as pd
from genai_prices import Usage, calc_price

# "input" is all input. The tokens that were read from the cache and those that
# were written to it are parts of it, as genai-prices wants it.
COUNTS = ["input", "cache_read", "cache_write", "output"]


def price_of(request: Any, provider: str) -> float | None:
    """The price in US dollars, or None when the price list has none."""
    sent_at: datetime = request.time
    try:
        price = calc_price(
            # Never an object of another package: genai-prices would read its
            # fields by their names, and their meaning can differ.
            Usage(
                input_tokens=int(request.input),
                cache_read_tokens=int(request.cache_read),
                cache_write_tokens=int(request.cache_write),
                output_tokens=int(request.output),
            ),
            model_ref=request.model,
            provider_id=provider,
            # Without it, the price would be the one of today.
            genai_request_timestamp=sent_at,
        )
    except LookupError:
        return None
    # The list also matches names that only begin alike, and a new model once got
    # the price of an older one that way.
    if price.model.id != request.model:
        return None
    return float(price.total_price)


def has_too_much_cache(requests: pd.DataFrame) -> pd.Series:
    # The tokens of the cache are a part of the input. When a provider reports more
    # of them than input, genai-prices raises an error, and no price would be right.
    return requests["cache_read"] + requests["cache_write"] > requests["input"]


def add_prices(requests: pd.DataFrame, provider: str) -> pd.DataFrame:
    # Each request on its own, because a model can cost more for a prompt over a
    # certain length. A request that failed has no counts, and so no price.
    can_be_priced = requests["input"].notna() & ~has_too_much_cache(requests)
    prices = [
        price_of(request, provider) if priced else None
        for request, priced in zip(requests.itertuples(), can_be_priced, strict=True)
    ]
    return requests.assign(
        price=pd.Series(prices, index=requests.index, dtype="float64")
    )


def models_without_price(requests: pd.DataFrame) -> list[str]:
    unpriced = requests["input"].notna() & requests["price"].isna()
    return sorted(requests[unpriced & ~has_too_much_cache(requests)]["model"].unique())
