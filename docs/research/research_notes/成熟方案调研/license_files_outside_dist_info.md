# License files outside the `.dist-info` folders, in two environments

Read on 2026-12-26 (US Eastern Time).

- Folder A: the product environment, `backend/.venv/lib/python3.13/site-packages/`.
- Folder B: the trial environment, `.../task5_where_inspect_lives/question_2_repository/evaluation/.venv/lib/python3.13/site-packages/`. `inspect_ai/` and `debugpy/` were left out.
- [R] = I read it in the file. [C] = my own conclusion. [C, unverified] = from my own knowledge, not stated in any file I read.

## Licenses outside the list

Line numbers are lines of the named file.

### A. Parts that are in the installed files, or that look so

| # | Package | Folder | File:line | License named | How we know it is inside |
|---|---|---|---|---|---|
| 1 | secure 2.0.2 (its data says MIT) | A, B | `secure/headers/*.py:5` in 12 files: cache_control, content_security_policy, cross_origin_embedder_policy, cross_origin_opener_policy, cross_origin_resource_policy, permissions_policy, referrer_policy, strict_transport_security, x_content_type_options, x_dns_prefetch_control, x_frame_options, x_permitted_cross_domain_policies | CC-BY-SA 2.5 | [R] The header comment says text by Mozilla Contributors (MDN) is under it. It is in installed source files. [C] Which lines of each file come from MDN is not marked. |
| 2 | textual 8.2.8 (data says MIT) | B | `textual/demo/game.py:165` | CC BY-SA 4.0 | [R] Inside a sample program held as a text string (`BF_CODE`, line 132). |
| 3 | mssql_python_odbc 18.6.2.2 | A, B | `mssql_python_odbc/libs/macos/{arm64,x86_64}/lib/MICROSOFT_ODBC_DRIVER_FOR_SQL_SERVER_LICENSE.txt:1`; `.../share/doc/msodbcsql18/LICENSE.txt:1`; `mssql_python_odbc-18.6.2.2.dist-info/licenses/mssql_python_odbc/licenses/MICROSOFT_ODBC_DRIVER_FOR_SQL_SERVER_LICENSE.txt:1`; METADATA `License: Other/Proprietary License` | Microsoft Software License Terms (proprietary) | [R] License files sit next to the driver library. |
| 4 | mssql_python_odbc 18.6.2.2 | A, B | `.../licenses/mssql_python_odbc/licenses/MICROSOFT_VISUAL_STUDIO_LICENSE.txt:1` | Microsoft Visual Studio 2017 license terms | [R] `libs/LICENSING:14` ties it to Windows DLLs. [C] No Windows DLL is installed here. |
| 5 | mssql_python 1.19.0 (data names no license) | A, B | `mssql_python-1.19.0.dist-info/licenses/LICENSE:33,42` | Microsoft ODBC Driver EULA, Visual C++ EULA | [R] Only for DLLs in `mssql_python\libs\win`. [C] Not installed here. |
| 6 | mssql_python_odbc 18.6.2.2 | A, B | `mssql_python_odbc/libs/macos/*/lib/libodbc.2.dylib`, `libodbcinst.2.dylib`, `libltdl.7.dylib` | No license file or name found for them. unixODBC and GNU libltdl are LGPL [C, unverified] | [R] RECORD lists them; `strings` of libodbc shows the name unixODBC. No installed file of this package that I searched names LGPL. |
| 7 | werkzeug 3.1.9 | A, B | `werkzeug/debug/shared/ICON_LICENSE.md:5-6` | CC-BY-2.5 or CC-BY-3.0 (the list has only CC-BY-4.0) | [R] Silk icon set. [C] The PNG files in the same folder are the icons. |
| 8 | mypy 2.4.1, librt 0.17.0 | A | `mypy-2.4.1.dist-info/licenses/LICENSE:90,208`; `librt-0.17.0.dist-info/licenses/LICENSE:89,207` | BeOpen Python license; CWI license (inside the Python license history; PSF-2.0 and CNRI are in the list) | [R] License text of code taken from CPython. |
| 9 | typing_extensions 4.16.0 (data says PSF-2.0) | A, B | `typing_extensions-4.16.0.dist-info/licenses/LICENSE:126,244` | BeOpen, CWI (same Python license history) | [R] |
| 10 | playwright 1.63.0 | A | `playwright/driver/package/lib/webp_codec.LICENSE:73` | University of Illinois/NCSA, offered as a choice with MIT (Emscripten) | [R] Linked into `webp_codec.wasm`. |
| 11 | numpy 2.5.5 | B | `numpy-2.5.5.dist-info/licenses/numpy/random/LICENSE.md:1` | NCSA ("dual" with BSD-3-Clause) | [R] Code of `numpy/random`. [C] The word dual does not say clearly whether it is a choice. |

### B. Named in a list of parts (SBOM) or in a license text; being inside is not certain

SBOM = a machine-readable list of components (CycloneDX JSON) inside `.dist-info/sboms/`.

| # | Package | Folder | File:line | License | Note |
|---|---|---|---|---|---|
| 12 | ruff 0.17.6 | A | `ruff-0.17.6.dist-info/sboms/ruff.cyclonedx.json:8141` (component `terminfo` 0.9.0) | **WTFPL** | [R] Marked scope "required". No WTFPL text in ruff's LICENSE. [C] Likely compiled into the ruff program in `.venv/bin`, which I did not open. |
| 13 | playwright 1.63.0 (Node.js) | A | `playwright/driver/LICENSE:2124` | Artistic License 2.0 (npm) | [R] Says npm is at `deps/npm`. [C] I found no `npm` folder under `playwright/`. |
| 14 | playwright 1.63.0 (Node.js) | A | `playwright/driver/LICENSE:843,872` | GPL-2.0+ / GPL-3.0+ with Autoconf exception | [R] ICU build files (`aclocal.m4`, `config.guess`). [C] Used to build, not installed. |
| 15 | numpy 2.5.5 | B | `numpy-2.5.5.dist-info/licenses/LICENSE.txt:135` | GPL-3.0-or-later WITH GCC exception (this is in the list for a part inside) | [R] Says it is in `numpy/.dylibs/`. [C] That folder is not installed here (macOS build). Listed for completeness, not outside the list. |

### C. A choice of licenses where one side is outside the list and another is inside

All [R] from SBOM files or a header. [C] The package may take the other side.

| Package | Folder | File:line | Expression |
|---|---|---|---|
| cryptography 50.0.2 | A, B | `.../sboms/cryptography-rust.cyclonedx.json:945` (self_cell) | Apache-2.0 OR GPL-2.0-only |
| pydantic_core 2.50.5 | A, B | `.../sboms/pydantic-core.cyclonedx.json:1804` (r-efi) | MIT OR Apache-2.0 OR LGPL-2.1-or-later |
| jiter 0.21.0 | B | `.../sboms/jiter-python.cyclonedx.json:928` (r-efi) | same as above |
| ruff 0.17.6 | A | `.../sboms/ruff.cyclonedx.json:7022` (ryu) | Apache-2.0 OR BSL-1.0 |
| ast_serialize 0.13.1 | A | `.../sboms/mypy_parser.cyclonedx.json:2229` (ryu) | Apache-2.0 OR BSL-1.0 |
| mssql_python_rs 0.5.0 | A, B | `.../sboms/mssql-py-core.cyclonedx.json:4160` (ryu) | Apache-2.0 OR BSL-1.0 |
| numpy 2.5.5 | B | `numpy/_core/include/numpy/random/libdivide.h:7` | zlib OR Boost |

[C, unverified] r-efi is for UEFI firmware, so it is probably not compiled into a macOS file.

## 1. License and notice files

| | A | B |
|---|---|---|
| Match the brief's names, inside `.dist-info` | 82 | 152 |
| Match the brief's names, outside | 9 | 18 |
| Of those outside, Python code that only has such a name | 2 | 4 |
| Of those outside, real license or notice files | 7 | 14 |
| More license files outside, with names the brief's pattern misses | 7 | 4 |

All outside files that match the brief's names:

Folder A:

- `mssql_python_odbc/libs/macos/arm64/share/doc/msodbcsql18/LICENSE.txt`
- `mssql_python_odbc/libs/macos/x86_64/share/doc/msodbcsql18/LICENSE.txt`
- `mypy/typeshed/LICENSE`
- `packaging/licenses/__init__.py`
- `packaging/licenses/_spdx.py`
- `playwright/driver/LICENSE`
- `playwright/driver/package/LICENSE`
- `playwright/driver/package/NOTICE`
- `playwright/driver/package/ThirdPartyNotices.txt`

Folder B:

- `COPYING`
- `anthropic/_vendor/httpx_aiohttp/LICENSE`
- `anthropic/_vendor/httpx_aiohttp/NOTICE.md`
- `anthropic/resources/beta/compliance/review/notices.py`
- `anthropic/types/beta/compliance/review/notice_list_params.py`
- `mdit_py_plugins/admon/LICENSE`
- `mdit_py_plugins/container/LICENSE`
- `mdit_py_plugins/deflist/LICENSE`
- `mdit_py_plugins/footnote/LICENSE`
- `mdit_py_plugins/front_matter/LICENSE`
- `mdit_py_plugins/texmath/LICENSE`
- `mssql_python_odbc/libs/macos/arm64/share/doc/msodbcsql18/LICENSE.txt`
- `mssql_python_odbc/libs/macos/x86_64/share/doc/msodbcsql18/LICENSE.txt`
- `numpy/_core/include/numpy/random/LICENSE.txt`
- `numpy/ma/LICENSE`
- `numpy/random/LICENSE.md`
- `packaging/licenses/__init__.py`
- `packaging/licenses/_spdx.py`

Code only [C]: `packaging/licenses/__init__.py`, `_spdx.py`, and in B two `anthropic/.../notice*.py` files.
`./COPYING` at the top of B belongs to shortuuid 1.0.13 [R in its RECORD]; BSD text.

Found by a wider name search [R]:

- `mssql_python_odbc/libs/LICENSING` (A, B)
- `mssql_python_odbc/libs/macos/{arm64,x86_64}/lib/MICROSOFT_ODBC_DRIVER_FOR_SQL_SERVER_LICENSE.txt` (A, B)
- `playwright/driver/package/lib/serverRegistry.js.LICENSE`, `utilsBundle.js.LICENSE`, `webp_codec.LICENSE` (A)
- `werkzeug/debug/shared/ICON_LICENSE.md` (A, B)

`AUTHORS` files in `.dist-info` were listed; none that I saw holds license text [C].
No `licenses` or `sboms` folder outside `.dist-info` holds anything other than the `packaging/licenses` code.

## 2. Other things that can carry a license of their own

### Compiled files, fonts and data archives (counts, [R] from `find`)

Folder A:
```
   1 6ec57f84c680d3a3778b__mypyc.cpython-313-darwin.so .so
   1 _argon2_cffi_bindings .so
   1 _cffi_backend.cpython-313-darwin.so .so
   1 ast_serialize .so
   2 charset_normalizer .so
   1 cryptography .so
   3 greenlet .so
   7 librt .so
   1 markupsafe .so
   2 mssql_py_core .dylib
   1 mssql_py_core .so
   1 mssql_python .so
   8 mssql_python_odbc .dylib
 131 mypy .so
 101 mypyc .so
   3 playwright .ttf
   1 playwright .wasm
   3 pooch .gz
   2 pooch .zip
   1 pydantic_core .so
```
Folder B:
```
   1 _argon2_cffi_bindings .so
   1 _cffi_backend.cpython-313-darwin.so .so
   4 aiohttp .so
 935 botocore .gz
   2 charset_normalizer .so
   1 cryptography .so
   1 dateutil .gz
   1 frozenlist .so
   1 ijson .so
   1 jiter .so
   1 markupsafe .so
   1 mmh3.cpython-313-darwin.so .so
   2 mssql_py_core .dylib
   1 mssql_py_core .so
   1 mssql_python .so
   8 mssql_python_odbc .dylib
   2 multidict .so
   2 numpy .a
   3 numpy .gz
  19 numpy .so
   1 propcache .so
   1 psutil .so
   1 pydantic_core .so
   1 regex .so
   1 rpds .so
   1 tiktoken .so
   1 wrapt .so
   1 yaml .so
   1 yarl .so
   2 zstandard .so
```
- Programs with no ending: only `playwright/driver/node` (Mach-O, 122,129,232 bytes; A). The `bin` folders in packages hold shell scripts only [R, `file`].
- `.gz`/`.zip`: botocore data (935), numpy random test data (3), dateutil zone data (1), pooch test data (A) [C on what they are].
- No large program under `copilot/` in either folder. The largest file there is generated Python (`copilot/_generated/rpc.py`, 6,673,655 bytes).
- Fonts: 3 copies of `codicon*.ttf` in `playwright/driver/package/lib/vite/` (A). [R] The name table names no license. No license file that I searched names it. [C, unverified] The codicon icons are published under CC-BY-4.0, which is in the list.
- [C] The web bundles under `playwright/driver/package/lib/vite/` have no license file next to them, although they are minified bundles that likely hold other people's code. `coreBundle.js:75807` carries an Apache-2.0 tag [R].

### Folders of copied code

| Package | Folder | What I saw |
|---|---|---|
| anthropic (B) | `anthropic/_vendor/httpx_aiohttp` | [R] httpx-aiohttp, BSD-3-Clause, with LICENSE and NOTICE.md |
| botocore (B) | `botocore/vendored` | [R] `six.py` MIT text; `requests/packages/urllib3` says MIT. [C] requests itself is Apache-2.0 |
| urllib3 (A, B) | `urllib3/contrib` | [C] The project's own add-ons, not copied code |
| agent_client_protocol (B) | `acp/contrib` | [R] No copy notice in the top 30 lines |

Copied code in folders with other names (from license files and headers):

- mypy (A): `mypy/typeshed` (Apache-2.0 and MIT, has LICENSE), `mypyc/lib-rt` (C code, includes a `base64` folder with no license file, one comment there names BSD-2; `pythoncapi_compat.h` is tagged 0BSD).
- numpy (B): highway, x86-simd-sort, pocketfft, dragon4, libdivide, pythoncapi-compat, random generators, lapack_lite.
- playwright (A): Node.js program with its `deps`; the `*Bundle.js` files; libwebp in the `.wasm`.
- greenlet (A): files derived from Stackless Python. regex (B): derived from CPython `re`.
- certifi (A, B): the Mozilla certificate list (MPL-2.0).
- pytest (A, B): `_pytest/_py` [C: copied from the `py` library; no header hit].

## 3. Search for license names

- 266 license-like files (both folders); 172 with different content. 563 matching lines. [R]
- Hits inside the list that matter: MPL-2.0 (pathspec, certifi, botocore NOTICE:56, ruff SBOM: colored, option-ext, version-ranges; platformdirs SBOM); Unicode (playwright LICENSE:373-413, many SBOM lines); PSF (greenlet, pathlib_abc, mypy, librt); CC0 (highway LICENSE:251; splitmix64; HdrHistogram at playwright LICENSE:2704); LLVM exception (SBOMs); Apache-2.0 for OpenSSL at playwright LICENSE:1505.
- Hits that are not findings [C]: GPL mentions in the Python license history and in the MPL text; "Mozilla" as a project name; Pygments lexer names (Tcl, CDDL) in AUTHORS; "UnicodeDammit" in BeautifulSoup AUTHORS; "public domain" about time zone data at playwright LICENSE:754-764.
- cryptography: `.../sboms/sbom.json` and `_rust.abi3.so` name OpenSSL 4.0.3 [R]. The SBOM gives no license for it, and I found no license text. [C, unverified] OpenSSL 3 and later are Apache-2.0.
- Stack Overflow links are in source files of httpx, httpx2, msal, msal_extensions, mypy, pooch, psutil, pydantic (v1), urllib3, uvicorn, fsspec, mmh3, numpy and playwright bundles [R]. They name no license, so they are not in the findings. [C, unverified] Stack Overflow content is under CC BY-SA; whether any code was copied was not checked.

## 4. The license that each package's data names

Packages with no license named in METADATA:

- agent_client_protocol 1.1.0 (B): its license file is Apache-2.0 [R].
- mssql_python 1.19.0 (A, B): its license file is MIT, plus Microsoft EULAs for Windows DLLs [R].

Outside the list by METADATA: mssql_python_odbc (`Other/Proprietary License`).

No license file in `.dist-info`: microsoft_copilot_sdk 2.0.16 and mssql_python_rs 0.5.0 (both say MIT in METADATA). mssql_python_rs ships `mssql_py_core/libs/macos/*/lib/mssqlodbc.dylib` (11.9 and 13.2 million bytes) with no license file for it [R].

| Package-version | Values in METADATA | Folder |
|---|---|---|
| agent_client_protocol-1.1.0 | (none) | B |
| aiobotocore-3.10.0 | License-Expression: Apache-2.0;  | B |
| aiohappyeyeballs-2.7.1 | License: PSF-2.0; C: OSI Approved :: Python Software Foundation License;  | B |
| aiohttp-3.14.5 | License-Expression: Apache-2.0 AND MIT;  | B |
| aioitertools-0.13.0 | License-Expression: MIT;  | B |
| aiosignal-1.4.0 | License: Apache 2.0; C: OSI Approved :: Apache Software License;  | B |
| annotated_doc-0.0.7 | License-Expression: MIT;  | A, B |
| annotated_types-0.8.0 | License-Expression: MIT; C: OSI Approved :: MIT License;  | A, B |
| anthropic-2.25.0 | License: Apache-2.0; C: OSI Approved :: Apache Software License;  | B |
| anyio-4.16.0 | License-Expression: MIT;  | A, B |
| argon2_cffi-25.1.0 | License-Expression: MIT;  | A, B |
| argon2_cffi_bindings-26.2.0 | License-Expression: MIT;  | A, B |
| ast_serialize-0.13.1 | License-Expression: MIT;  | A |
| attrs-26.1.0 | License-Expression: MIT;  | B |
| azure_core-1.41.0 | License-Expression: MIT;  | A, B |
| azure_identity-1.27.1 | License-Expression: MIT;  | A, B |
| beautifulsoup4-4.15.0 | License: MIT License; C: OSI Approved :: MIT License;  | B |
| boto3-1.43.117 | License: Apache-2.0;  | B |
| botocore-1.43.117 | License: Apache-2.0;  | B |
| certifi-2026.11.20 | License: MPL-2.0; C: OSI Approved :: Mozilla Public License 2.0 (MPL 2.0);  | A, B |
| cffi-2.1.1 | License-Expression: MIT-0;  | A, B |
| charset_normalizer-3.5.3 | License: MIT;  | A, B |
| click-8.5.1 | License-Expression: BSD-3-Clause;  | A, B |
| cryptography-50.0.2 | License-Expression: Apache-2.0 OR BSD-3-Clause;  | A, B |
| docstring_parser-0.18.0 | License: MIT; C: OSI Approved :: MIT License;  | B |
| fastapi-0.165.0 | License-Expression: MIT;  | A, B |
| frozenlist-1.8.0 | License: Apache-2.0;  | B |
| fsspec-2026.6.0 | License-Expression: BSD-3-Clause;  | B |
| genai_prices-0.4.1 | License-Expression: MIT; C: OSI Approved :: MIT License;  | B |
| greenlet-3.5.6 | License-Expression: MIT AND PSF-2.0;  | A |
| h11-0.16.0 | License: MIT; C: OSI Approved :: MIT License;  | A, B |
| httpcore-1.0.9 | License-Expression: BSD-3-Clause; C: OSI Approved :: BSD License;  | A, B |
| httpcore2-2.16.2 | License-Expression: BSD-3-Clause; C: OSI Approved :: BSD License;  | A, B |
| httpx-0.28.1 | License: BSD-3-Clause; C: OSI Approved :: BSD License;  | A, B |
| httpx2-2.16.2 | License-Expression: BSD-3-Clause; C: OSI Approved :: BSD License;  | A, B |
| idna-3.20 | License-Expression: BSD-3-Clause;  | A, B |
| ijson-3.6.0 | License-Expression: BSD-3-Clause AND ISC;  | B |
| iniconfig-2.3.1 | License-Expression: MIT;  | A, B |
| jiter-0.21.0 | License-Expression: MIT;  | B |
| jmespath-1.1.0 | License: MIT; C: OSI Approved :: MIT License;  | B |
| jsonlines-4.0.0 | License: BSD; C: OSI Approved :: BSD License;  | B |
| jsonpatch-1.49 | License-Expression: BSD-3-Clause;  | B |
| jsonpath_ng-1.18.0 | License-Expression: Apache-2.0;  | B |
| jsonpointer-3.13 | License-Expression: BSD-3-Clause;  | B |
| jsonref-1.1.0 | License: MIT;  | B |
| jsonschema-4.26.0 | License-Expression: MIT;  | B |
| jsonschema_specifications-2025.9.1 | License-Expression: MIT;  | B |
| librt-0.17.0 | License-Expression: MIT;  | A |
| linkify_it_py-2.2.3 | License: MIT; C: OSI Approved :: MIT License;  | B |
| markdown_it_py-4.4.0 | C: OSI Approved :: MIT License;  | B |
| markupsafe-3.0.4 | License-Expression: BSD-3-Clause;  | A, B |
| mdit_py_plugins-0.8.0 | C: OSI Approved :: MIT License;  | B |
| mdurl-0.1.2 | C: OSI Approved :: MIT License;  | B |
| microsoft_copilot_sdk-2.0.16 | License-Expression: MIT;  | A, B |
| mmh3-5.3.2 | License: MIT License; C: OSI Approved :: MIT License;  | B |
| msal-1.39.0 | License: MIT; C: OSI Approved :: MIT License;  | A, B |
| msal_extensions-1.3.1 | License: MIT License; C: OSI Approved :: MIT License;  | A, B |
| mssql_python-1.19.0 | (none) | A, B |
| mssql_python_odbc-18.6.2.2 | License: Other/Proprietary License; C: Other/Proprietary License;  | A, B |
| mssql_python_rs-0.5.0 | C: OSI Approved :: MIT License; License: MIT;  | A, B |
| multidict-7.3.0 | License-Expression: Apache-2.0;  | B |
| mypy-2.4.1 | License-Expression: MIT;  | A |
| mypy_extensions-1.2.0 | License-Expression: MIT;  | A |
| nest_asyncio2-1.7.4 | License: BSD; C: OSI Approved :: BSD License;  | B |
| numpy-2.5.5 | License-Expression: BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0;  | B |
| opentelemetry_api-1.45.2 | License-Expression: Apache-2.0;  | A, B |
| packaging-26.4 | License-Expression: Apache-2.0 OR BSD-2-Clause;  | A, B |
| pathlib_abc-0.5.2 | License: 1. This LICENSE AGREEMENT is between the Python Software Foundation; C: OSI Approved :: Python Software Foundation License;  | B |
| pathspec-1.1.1 | C: OSI Approved :: Mozilla Public License 2.0 (MPL 2.0);  | A |
| platformdirs-4.16.0 | License-Expression: MIT;  | A, B |
| playwright-1.63.0 | License-Expression: Apache-2.0;  | A |
| pluggy-1.7.0 | License: MIT; C: OSI Approved :: MIT License;  | A, B |
| pooch-1.9.0 | License-Expression: BSD-3-Clause;  | A |
| propcache-0.5.4 | License: Apache-2.0;  | B |
| psutil-7.2.2 | License: BSD-3-Clause;  | B |
| pwdlib-0.4.2 | C: OSI Approved :: MIT License;  | A, B |
| pycparser-3.12 | License-Expression: BSD-3-Clause;  | A, B |
| pydantic-2.14.4 | License-Expression: MIT;  | A, B |
| pydantic_core-2.50.5 | License-Expression: MIT;  | A, B |
| pydantic_settings-2.16.3 | License-Expression: MIT; C: OSI Approved :: MIT License;  | A, B |
| pyee-13.0.1 | License: MIT; C: OSI Approved :: MIT License;  | A |
| pygments-2.21.0 | License-Expression: BSD-2-Clause;  | A, B |
| pyjwt-2.15.1 | License-Expression: MIT;  | A, B |
| pytest-9.2.0 | License-Expression: MIT;  | A, B |
| pytest_httpserver-1.2.1 | License-Expression: MIT;  | A, B |
| python_dateutil-2.9.0.post0 | License: Dual License; C: OSI Approved :: BSD License; C: OSI Approved :: Apache Software License;  | B |
| python_dateutil-4.0.0 | License-Expression: BSD-3-Clause;  | A |
| python_dotenv-1.2.4 | License: BSD-3-Clause;  | A, B |
| python_multipart-0.0.34 | License-Expression: Apache-2.0; C: OSI Approved :: Apache Software License;  | A, B |
| pyyaml-6.0.5 | License: MIT; C: OSI Approved :: MIT License;  | B |
| referencing-0.37.0 | License-Expression: MIT;  | B |
| regex-2026.12.25 | License-Expression: Apache-2.0 AND CNRI-Python;  | B |
| requests-2.34.2 | License: Apache-2.0; C: OSI Approved :: Apache Software License;  | A, B |
| rich-15.0.0 | License: MIT; C: OSI Approved :: MIT License;  | B |
| rpds_py-2026.12.2 | License-Expression: MIT;  | B |
| ruff-0.17.6 | License-Expression: MIT;  | A |
| s3fs-2026.6.0 | License: BSD; C: OSI Approved :: BSD License;  | B |
| s3transfer-0.19.5 | License: Apache License 2.0; C: OSI Approved :: Apache Software License;  | B |
| secure-2.0.2 | License-Expression: MIT;  | A, B |
| semver-3.2.2 | License-Expression: BSD-3-Clause;  | B |
| shortuuid-1.0.13 | License: BSD-3-Clause; C: OSI Approved :: BSD License;  | B |
| six-1.17.0 | License: MIT; C: OSI Approved :: MIT License;  | B |
| sniffio-1.3.1 | License: MIT OR Apache-2.0; C: OSI Approved :: MIT License; C: OSI Approved :: Apache Software License;  | B |
| soupsieve-4.1.6 | License-Expression: MIT; C: OSI Approved :: MIT License;  | B |
| starlette-1.10.0 | License-Expression: BSD-3-Clause;  | A, B |
| tenacity-9.2.1 | License-Expression: Apache-2.0;  | B |
| textual-8.2.8 | License: MIT; C: OSI Approved :: MIT License;  | B |
| tiktoken-0.14.0 | License: MIT License;  | B |
| truststore-0.10.5 | License-Expression: MIT;  | A, B |
| typing_extensions-4.16.0 | License-Expression: PSF-2.0;  | A, B |
| typing_inspection-0.4.5 | License-Expression: MIT;  | A, B |
| tzdata-2026.6 | License: Apache-2.0;  | A |
| universal_pathlib-0.3.11 | License-Expression: MIT;  | B |
| urllib3-2.8.0 | License-Expression: MIT;  | A, B |
| uvicorn-0.54.0 | License-Expression: BSD-3-Clause;  | A, B |
| werkzeug-3.1.9 | License-Expression: BSD-3-Clause;  | A, B |
| wrapt-2.5.2 | License-Expression: BSD-2-Clause;  | B |
| yarl-1.25.1 | License: Apache-2.0;  | B |
| zipfile_zstd-0.0.4 | License: UNKNOWN; C: OSI Approved :: MIT License;  | B |
| zipp-4.1.2 | License-Expression: MIT;  | B |
| zstandard-0.26.0 | License-Expression: BSD-3-Clause;  | B |

## 5. Sorted result

The findings tables are at the top (A: inside or likely; B: not certain; C: choices).

## Commands, to repeat the search

All scripts are in the scratch folder:

- `find.sh`: file lists and the name search (point 1).
- `read.sh` and `heads.sh`: word search in license files and first lines of each.
- `meta.sh`: METADATA values.
- `more.sh`, `more2.sh`: top comments of copied code, and a word search in all text files.

Also, run by hand: `find` by ending and folder name; `file` on files with no ending and in `bin`; `/usr/bin/grep -oE '"(expression|id)": *"..."'` on the SBOM files; `/usr/bin/strings` on `.so` and `.dylib` files for GPL words; `tr -d '\0'` with `strings` on one font.

## What I did not read

- I searched by words and read the hits and the lines around some of them. I did not read the license files in full. A license that none of my words matches, in the middle of a long file, would be missed.
- Files that are the same byte for byte were read once.
- The search in all text files used a shorter word list than the one for license files. It left out `.json`, `.gz`, `.pyc`, `METADATA`, and files in `licenses`/`sboms` folders (those were covered by the other searches).
- I did not open: `.pyc`, `.gz`, `.zip`, images, `.wasm` (beyond `strings`), `.a`, the `playwright/driver/node` program, programs in `.venv/bin`, `inspect_ai/`, `debugpy/`.
- Compiled files were only checked with `strings` for GPL words (and OpenSSL in A). A statically linked part with no such text does not show.
- The SBOM license values were filtered by text. An entry with only a license name and no `id` or `expression` may be missed.
- No web. Nothing about upstream projects was checked.

## The scripts of the search

The reader's scripts, as it left them. The two folders are the ones that
the start of this note names.

### `find.sh`

```sh
#!/bin/sh
S=/private/tmp/claude-501/s/081381990855/scratchpad/task5_environment_scan
A=/Users/kevinyang/GitHub/AI-Articheture-Research/.claude/worktrees/answer-tried-again-246c19/backend/.venv/lib/python3.13/site-packages
B=/private/tmp/claude-501/s/081381990855/scratchpad/task5_where_inspect_lives/question_2_repository/evaluation/.venv/lib/python3.13/site-packages
for k in A B; do
  eval D=\$$k
  cd "$D" || exit 1
  find . \( -path ./inspect_ai -o -path ./debugpy \) -prune -o -print > $S/$k.all
  [ $k = A ] && find . -print > $S/$k.all
  find . \( -path ./inspect_ai -o -path ./debugpy \) -prune -o \( -type f -o -type l \) -print > $S/$k.files
  [ $k = A ] && find . \( -type f -o -type l \) -print > $S/$k.files
  /usr/bin/grep -iE '/(LICEN[SC]E[^/]*|COPYING[^/]*|COPYRIGHT[^/]*|NOTICE[^/]*|PATENTS[^/]*|[^/]*THIRD[^/]*PART[^/]*|[^/]*\.LICENSE\.txt|AUTHORS[^/]*)$|/(licenses|sboms)/' $S/$k.files | sort > $S/$k.lic
  /usr/bin/grep -E '\.dist-info/' $S/$k.lic > $S/$k.lic_in
  /usr/bin/grep -vE '\.dist-info/' $S/$k.lic > $S/$k.lic_out
done
```

### `read.sh`

```sh
#!/bin/sh
S=/private/tmp/claude-501/s/081381990855/scratchpad/task5_environment_scan; cd $S
A=/Users/kevinyang/GitHub/AI-Articheture-Research/.claude/worktrees/answer-tried-again-246c19/backend/.venv/lib/python3.13/site-packages
B=$S/../task5_where_inspect_lives/question_2_repository/evaluation/.venv/lib/python3.13/site-packages
TAB=$(printf '\t')
: > lic_all.tsv
for k in A B; do
 if [ $k = A ]; then D=$A; else D=$B; fi
 { cat $k.lic; /usr/bin/grep -iE '/[^/]*(LICEN[SC][^/]*|LICENSING)$' $k.files; } | /usr/bin/grep -vE '\.pyc?$' | sort -u > $k.scan
 while IFS= read -r f; do printf '%s\t%s\t%s\n' "$(cksum < "$D/$f" | tr ' ' _)" $k "$f"; done < $k.scan >> lic_all.tsv
done
sort -s -u -t"$TAB" -k1,1 lic_all.tsv > lic_uniq.tsv
P='(^|[^A-Za-z])(A?GPL|LGPL|EPL|CDDL|SIL|OFL|BSL|ZPL|NCSA|curl|Tcl|EULA|HPND|CNRI|CWI|IJG|Boost|Zope)([^A-Za-z]|$)|General Public|Eclipse|Common Development|Open Font|Creative Commons|CC[- ]BY|OpenSSL|SSLeay|Artistic|WTFPL|bzip2|JSON License|used for Good|non-?commercial|Business Source|Server Side Public|Elastic License|Commons Clause|proprietary|Historical Permission|Python Software Foundation|BeOpen|Unicode|LLVM|libpng|FreeType|Mozilla|public domain'
: > hits.tsv
while IFS="$TAB" read -r c k f; do
 if [ $k = A ]; then D=$A; else D=$B; fi
 LC_ALL=C /usr/bin/grep -aniE "$P" "$D/$f" < /dev/null | cut -c1-200 | while IFS= read -r l; do printf '%s\t%s\t%s\n' $k "$f" "$l"; done >> hits.tsv
done < lic_uniq.tsv
```

### `heads.sh`

```sh
#!/bin/sh
S=/private/tmp/claude-501/s/081381990855/scratchpad/task5_environment_scan; cd $S
A=/Users/kevinyang/GitHub/AI-Articheture-Research/.claude/worktrees/answer-tried-again-246c19/backend/.venv/lib/python3.13/site-packages
B=$S/../task5_where_inspect_lives/question_2_repository/evaluation/.venv/lib/python3.13/site-packages
TAB=$(printf '\t')
while IFS="$TAB" read -r c k f; do
 if [ $k = A ]; then D=$A; else D=$B; fi
 case "$f" in *cyclonedx*|*/sboms/*) continue;; esac
 kind=""
 /usr/bin/grep -aqi 'Permission is hereby granted' "$D/$f" && kind="${kind}mit "
 /usr/bin/grep -aqi 'Apache License' "$D/$f" && kind="${kind}apache "
 /usr/bin/grep -aqi 'Redistribution and use' "$D/$f" && kind="${kind}bsd "
 /usr/bin/grep -aqi 'Permission to use, copy, modify' "$D/$f" && kind="${kind}isc-like "
 n=$(wc -l < "$D/$f" | tr -d ' ')
 printf '%s %s [%s] %sL | %s\n' $k "$f" "$kind" $n "$(/usr/bin/grep -a -m2 '[A-Za-z]' "$D/$f" | tr '\n\r' '  ' | cut -c1-90)"
done < lic_uniq.tsv
```

### `meta.sh`

```sh
#!/bin/sh
S=/private/tmp/claude-501/s/081381990855/scratchpad/task5_environment_scan; cd $S
A=/Users/kevinyang/GitHub/AI-Articheture-Research/.claude/worktrees/answer-tried-again-246c19/backend/.venv/lib/python3.13/site-packages
B=$S/../task5_where_inspect_lives/question_2_repository/evaluation/.venv/lib/python3.13/site-packages
for k in A B; do
 if [ $k = A ]; then D=$A; else D=$B; fi
 for m in "$D"/*.dist-info/METADATA; do
  d=$(basename "$(dirname "$m")" .dist-info)
  case "$d" in inspect_ai-*|debugpy-*) continue;; esac
  v=$(awk '/^\r?$/{exit} /^License:|^License-Expression:|^Classifier: License ::/{sub(/\r$/,""); sub(/^Classifier: License :: /,"C: "); printf "%s; ", substr($0,1,90)}' "$m")
  printf '%s\t%s\t%s\n' $k "$d" "$v"
 done
done > meta.tsv
```

### `more.sh`

```sh
#!/bin/sh
S=/private/tmp/claude-501/s/081381990855/scratchpad/task5_environment_scan
A=/Users/kevinyang/GitHub/AI-Articheture-Research/.claude/worktrees/answer-tried-again-246c19/backend/.venv/lib/python3.13/site-packages
B=$S/../task5_where_inspect_lives/question_2_repository/evaluation/.venv/lib/python3.13/site-packages
P='SPDX-License-Identifier|GNU (Lesser |Library |Affero )?General Public|Eclipse Public|Mozilla Public License|Open Font License|Creative Commons|licensed under the (L?GPL|Zope|CDDL|Artistic|Boost)|Boost Software License|Zope Public'
for k in A B; do
 if [ $k = A ]; then D=$A; else D=$B; fi
 cd "$D"
 LC_ALL=C /usr/bin/grep -rIE "$P" . --exclude='*.pyc' --exclude='*.json' --exclude-dir='*.dist-info' --exclude-dir=inspect_ai --exclude-dir=debugpy 2>/dev/null | cut -c1-200 > $S/$k.spdx
 echo "== $k copied"; 
 for d in urllib3/contrib acp/contrib anthropic/_vendor botocore/vendored _pytest/_py; do [ -d $d ] || continue; echo "-- $d"; find $d -name '*.py' | while read -r f; do h=$(head -30 "$f" | /usr/bin/grep -iE 'licen|copyright|vendor|copied|taken from|derived' | head -3 | cut -c1-110 | tr '\n' ' '); [ -n "$h" ] && echo "$f: $h"; done; done
done
```

### `more2.sh`

```sh
#!/bin/sh
S=/private/tmp/claude-501/s/081381990855/scratchpad/task5_environment_scan
A=/Users/kevinyang/GitHub/AI-Articheture-Research/.claude/worktrees/answer-tried-again-246c19/backend/.venv/lib/python3.13/site-packages
B=$S/../task5_where_inspect_lives/question_2_repository/evaluation/.venv/lib/python3.13/site-packages
P='CC[ -]BY|creativecommons\.org|stackoverflow\.com|[^a-z]L?GPL[^a-z]|General Public License|(licensed|released|distributed) under [^.]{0,40}(Boost|Artistic|Eclipse|Mozilla|zlib|public domain|curl|OFL|NCSA|WTFPL|Unlicense|CC0|Python Software|PSF)'
for k in A B; do
 if [ $k = A ]; then D=$A; else D=$B; fi
 cd "$D"
 LC_ALL=C /usr/bin/grep -rInE "$P" . --exclude='*.pyc' --exclude='*.json' --exclude='*.gz' --exclude='*LICEN*' --exclude='METADATA' --exclude='NOTICE*' --exclude-dir=sboms --exclude-dir=licenses --exclude-dir=inspect_ai --exclude-dir=debugpy 2>/dev/null | cut -c1-170 > $S/$k.code
done
```

## What the main agent checked

On 2026-12-26 the main agent checked these findings in the installed files
of the backend's environment. It read no other finding of this note a second
time.

- `secure` 2.0.2 is a package that the product names in
  `backend/pyproject.toml`. Twelve files of `secure/headers/` have the line
  that puts text of the MDN Web Docs under CC-BY-SA 2.5. The line does not
  say which lines of the file are that text.
- The folder `mssql_python_odbc/libs/macos/arm64/lib/` holds
  `libmsodbcsql.18.dylib`, the license file of the Microsoft driver, and
  three more libraries: `libodbc.2.dylib`, `libodbcinst.2.dylib` and
  `libltdl.7.dylib`. The file `mssql_python_odbc/libs/LICENSING` speaks of
  the libraries for Windows only. No file names a license for the three.
  That they are under the LGPL is the reader's own knowledge and is not
  verified.
- `werkzeug/debug/shared/ICON_LICENSE.md` names CC-BY-2.5 or CC-BY-3.0 for a
  set of icons. `werkzeug` comes with `pytest-httpserver`, a tool of the
  tests, which the image of the product does not hold.
- The list of parts of `ruff` 0.17.6 names the part `terminfo` 0.9.0, with
  the scope "required", under the WTFPL.

Which of the packages the image of the product holds, by
`backend/pyproject.toml`: `secure`, and `mssql-python` with the packages
that it brings. `typing_extensions` too: `fastapi`, `pydantic`,
`pydantic_core` and others require it with no condition, so row 9 of the
first table is about a package of the product. `playwright`,
`pytest-httpserver` with `werkzeug`, `ruff` and `mypy` are tools of the
checks. The `Dockerfile` installs with `uv sync --locked --no-dev`, so the
image does not hold them.

The image is built for Linux. Everything in this note was seen in installs
for macOS. No wheel for Linux was read.

What `reviewer` found on 2026-12-26, when it checked this note against the
installed files:

- One miss. `aiohappyeyeballs` 2.7.1, in the environment of the trial,
  holds the agreements of BeOpen and of CWI in its license file, as
  `typing_extensions` does. Row 9 does not list it. So the search was not
  complete even for words that it looked for. The main agent saw both
  agreements in that file.
- The line of `textual/demo/game.py` with the link to CC BY-SA 4.0 is 166,
  and not 165.

No workflow of this repository builds or pushes an image. The owner builds
the image and puts it into the owner's own registry.

The reader worked from a brief of the main agent. The reader ran on the
model Sonnet.
