"""The whole product on one address: the built page and the API.

In development, the development server of the frontend serves the page and
passes each call under /api on to the backend, with /api taken off. In the
container, the object made here does the same two things, so the page and
the API need no change.

The object made here also adds the security headers to every response, and
its API has no pages of generated API documentation. The development server
and the backend that runs alone (app.main:app) do neither.

Start it with: uvicorn --factory app.product:create_product
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import cast

from secure import ContentSecurityPolicy, Preset, Secure
from secure.headers import (
    CacheControl,
    CrossOriginEmbedderPolicy,
    XDnsPrefetchControl,
)
from secure.middleware import SecureASGIMiddleware
from starlette.applications import Starlette
from starlette.routing import Mount
from starlette.staticfiles import StaticFiles
from starlette.types import ASGIApp

from app.config import get_settings
from app.main import create_api

# The same prefix as API_PREFIX in frontend/src/backend.ts and the proxy rule
# in frontend/vite.config.ts.
API_PREFIX = "/api"

# The Content-Security-Policy of the product. It tells the browser to load
# scripts, styles, images and fonts, and to send calls, only from and to the
# product's own address; to load no plugin; and to let no page of another
# address show this one in a frame. So an image that an answer smuggles onto
# the page cannot send text of the conversation to another server.
# It is a constant and not a setting on purpose: a setting could weaken it
# with no failing test. It holds no 'unsafe-inline', no 'unsafe-eval', no
# wildcard, no data: and no upgrade-insecure-requests; the last one would
# turn the address of the test listener of the browser test into an https
# address, and that test could then pass for the wrong reason.
CONTENT_SECURITY_POLICY = (
    ContentSecurityPolicy()
    .default_src("'self'")
    .script_src("'self'")
    .style_src("'self'")
    .img_src("'self'")
    .font_src("'self'")
    .connect_src("'self'")
    .object_src("'none'")
    .base_uri("'none'")
    .frame_ancestors("'none'")
    .form_action("'self'")
)


def security_headers() -> Secure:
    # Starts from the strict set of the package secure. Two of its headers
    # are taken out, because the plan does not ask for them: the one that
    # forbids the browser to keep the files of the page, and
    # Cross-Origin-Embedder-Policy. Its own policy is replaced by the one
    # above. The rest stays as the set gives it, for example
    # Referrer-Policy: no-referrer. See docs/sources.md.
    #
    # One header is added, X-DNS-Prefetch-Control: off, as the set BASIC of
    # the package has it. A browser may look up the host name of a link on
    # the page before any click. An answer could hold a link whose host name
    # carries text of the conversation, and the name server of an attacker
    # would see the lookup. "off" is for a page whose links its owner does
    # not control. No test of the project can see a lookup of a name: the
    # tests show only that the header is sent.
    headers = Secure.from_preset(Preset.STRICT)
    kept = [
        CONTENT_SECURITY_POLICY if isinstance(header, ContentSecurityPolicy) else header
        for header in headers.headers_list
        if not isinstance(header, CacheControl | CrossOriginEmbedderPolicy)
    ]
    headers.headers_list = [*kept, XDnsPrefetchControl().disable()]
    return headers


def create_product() -> ASGIApp:
    # A function and not an object made at import, so that the folder of the
    # page is read from the settings when the product is made. Tests set the
    # folder before they call it.
    settings = get_settings()
    # StaticFiles refuses a folder that does not exist, so a container with a
    # wrong folder fails at start and not at the first request.
    page = StaticFiles(directory=settings.built_page_folder, html=True)
    # The copy of the API for the container, with no documentation pages. It
    # is made here, next to the headers, so that the two cannot come apart.
    api = create_api(with_documentation=False)

    @asynccontextmanager
    async def lifespan(product: Starlette) -> AsyncIterator[None]:
        # Starlette does not run the start and the stop of an application
        # that is mounted inside another. So this runs them for the API: they
        # make the tables and start the runtime of the SDK, and at the end
        # stop it.
        async with api.router.lifespan_context(api):
            yield

    # A plain Starlette object, not a FastAPI one, so that it adds no pages of
    # its own, such as generated API documentation. Its only parts are these
    # two. The API comes first: every address under /api goes to it, also an
    # address it does not know, which it answers with its own 404.
    routes = Starlette(
        lifespan=lifespan,
        routes=[
            Mount(API_PREFIX, app=api),
            Mount("/", app=page),
        ],
    )
    # The headers are added around the whole Starlette object, and not with
    # its own list of middleware. That list sits inside the part of Starlette
    # that answers 500 when a request fails, so that answer would have no
    # headers. backend/tests/test_product.py shows it.
    product = SecureASGIMiddleware(routes, secure=security_headers())
    # The package gives its middleware wider types than the ASGI types of
    # Starlette, which uvicorn and the test client take, so mypy needs to be
    # told that it is an ASGI application.
    return cast(ASGIApp, product)
