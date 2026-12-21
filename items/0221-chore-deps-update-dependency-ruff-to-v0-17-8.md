# #221 chore(deps): update dependency ruff to v0.17.8

- Kind: pull, state: closed, by renovate, created 2026-12-20T09:16:17-08:00
- Labels: merge-queue; milestone: none
- refs/pull/221/head -> main, merged: True

This PR contains the following updates:

| Package | Change | [Age](https://docs.renovatebot.com/merge-confidence/) | [Confidence](https://docs.renovatebot.com/merge-confidence/) |
|---|---|---|---|
| [ruff](https://docs.astral.sh/ruff) ([source](https://github.com/astral-sh/ruff), [changelog](https://github.com/astral-sh/ruff/blob/main/CHANGELOG.md)) | `0.17.5` → `0.17.8` | ![age](https://developer.mend.io/api/mc/badges/age/pypi/ruff/0.17.8?slim=true) | ![confidence](https://developer.mend.io/api/mc/badges/confidence/pypi/ruff/0.17.5/0.17.8?slim=true) |

---

### Release Notes

<details>
<summary>astral-sh/ruff (ruff)</summary>

### [`v0.17.8`](https://github.com/astral-sh/ruff/blob/HEAD/CHANGELOG.md#0178)

[Compare Source](https://github.com/astral-sh/ruff/compare/0.17.7...0.17.8)

Released on 2026-12-17.

##### Preview features

- Update categories of 224 rules ([#&#8203;31689](https://github.com/astral-sh/ruff/pull/31689), [#&#8203;31690](https://github.com/astral-sh/ruff/pull/31690), [#&#8203;31694](https://github.com/astral-sh/ruff/pull/31694), [#&#8203;31695](https://github.com/astral-sh/ruff/pull/31695), [#&#8203;31697](https://github.com/astral-sh/ruff/pull/31697), [#&#8203;31698](https://github.com/astral-sh/ruff/pull/31698), [#&#8203;31700](https://github.com/astral-sh/ruff/pull/31700), [#&#8203;31701](https://github.com/astral-sh/ruff/pull/31701), [#&#8203;31734](https://github.com/astral-sh/ruff/pull/31734), [#&#8203;31735](https://github.com/astral-sh/ruff/pull/31735), [#&#8203;31756](https://github.com/astral-sh/ruff/pull/31756), [#&#8203;31758](https://github.com/astral-sh/ruff/pull/31758), [#&#8203;31760](https://github.com/astral-sh/ruff/pull/31760), [#&#8203;31831](https://github.com/astral-sh/ruff/pull/31831), [#&#8203;31832](https://github.com/astral-sh/ruff/pull/31832), [#&#8203;31839](https://github.com/astral-sh/ruff/pull/31839), [#&#8203;31894](https://github.com/astral-sh/ruff/pull/31894), [#&#8203;31897](https://github.com/astral-sh/ruff/pull/31897))

  The following rules are now enabled by default:

    <details markdown="1">
    <summary>Rules</summary>

  - `not-in-test` (`E713`)
  - `not-is-test` (`E714`)
  - `unexpected-special-method-signature` (`PLE0302`)
  - `unspecified-encoding` (`PLW1514`) for targets before Python 3.15
  - `pytest-extraneous-scope-function` (`PT003`)
  - `path-constructor-current-directory` (`PTH201`)
  - `unclear-boolean-precedence` (`RUF021`)
  - `noqa-comments` (`RUF105`)
  - `rule-codes-in-selectors` (`RUF201`)
  - `suspicious-mktemp-usage` (`S306`)
  - `suspicious-unverified-context-usage` (`S323`)
  - `suspicious-telnetlib-import` (`S401`)
  - `request-with-no-cert-validation` (`S501`)
  - `ssl-insecure-version` (`S502`)
  - `ssl-with-bad-defaults` (`S503`)
  - `ssl-with-no-version` (`S504`)
  - `weak-cryptographic-key` (`S505`)
  - `unsafe-yaml-load` (`S506`)
  - `ssh-no-host-key-verification` (`S507`)
  - `snmp-insecure-version` (`S508`)
  - `snmp-weak-cryptography` (`S509`)
  - `dict-get-with-none-default` (`SIM910`)
  - `functional-typed-dict` (`UP013`)
  - `redundant-open-modes` (`UP015`)

    </details>

  The following rules are no longer enabled by default:

    <details markdown="1">
    <summary>Rules</summary>

  - `django-model-without-dunder-str` (`DJ008`)
  - `pandas-use-of-dot-is-null` (`PD003`)
  - `pandas-use-of-dot-not-null` (`PD004`)
  - `useless-import-alias` (`PLC0414`)
  - `pytest-parameter-with-default-value` (`PT028`)
  - `float-equality-comparison` (`RUF069`)
  - `in-dict-keys` (`SIM118`)
  - `unnecessary-class-parentheses` (`UP039`)

    </details>

  The `security` category has been removed. The full list of category changes is shown below:

    <details markdown="1">
    <summary>Rule category changes</summary>

  | Code       | Rule                                                | Old category  | New category  |
  | ---------- | --------------------------------------------------- | ------------- | ------------- |
  | `ANN001`   | `unannotated-parameter`                             | `pedantic`    | `restriction` |
  | `ANN002`   | `unannotated-args`                                  | `pedantic`    | `restriction` |
  | `ANN003`   | `unannotated-kwargs`                                | `pedantic`    | `restriction` |
  | `ANN201`   | `missing-return-annotation-for-public-function`     | `pedantic`    | `restriction` |
  | `ANN202`   | `missing-return-annotation-for-private-function`    | `pedantic`    | `restriction` |
  | `ANN204`   | `missing-return-annotation-for-special-method`      | `pedantic`    | `restriction` |
  | `ANN205`   | `missing-return-annotation-for-static-method`       | `pedantic`    | `restriction` |
  | `ANN206`   | `missing-return-annotation-for-class-method`        | `pedantic`    | `restriction` |
  | `ASYNC116` | `long-sleep-not-forever`                            | `style`       | `suspicious`  |
  | `C403`     | `unnecessary-list-comprehension-set`                | `complexity`  | `performance` |
  | `C404`     | `unnecessary-list-comprehension-dict`               | `complexity`  | `performance` |
  | `C411`     | `unnecessary-list-call`                             | `complexity`  | `performance` |
  | `C413`     | `unnecessary-list-call-around-sorted`               | `complexity`  | `performance` |
  | `C414`     | `unnecessary-double-cast-or-process`                | `complexity`  | `performance` |
  | `C415`     | `unnecessary-subscript-reversal`                    | `complexity`  | `performance` |
  | `C418`     | `unnecessary-literal-within-dict-call`              | `complexity`  | `performance` |
  | `C419`     | `unnecessary-comprehension-in-any-or-all`           | `complexity`  | `performance` |
  | `CPY001`   | `missing-copyright-notice`                          | `pedantic`    | `restriction` |
  | `D100`     | `undocumented-public-module`                        | `pedantic`    | `restriction` |
  | `D101`     | `undocumented-public-class`                         | `pedantic`    | `restriction` |
  | `D102`     | `undocumented-public-method`                        | `pedantic`    | `restriction` |
  | `D103`     | `undocumented-public-function`                      | `pedantic`    | `restriction` |
  | `D104`     | `undocumented-public-package`                       | `pedantic`    | `restriction` |
  | `D105`     | `undocumented-magic-method`                         | `pedantic`    | `restriction` |
  | `D106`     | `undocumented-public-nested-class`                  | `pedantic`    | `restriction` |
  | `D107`     | `undocumented-public-init`                          | `pedantic`    | `restriction` |
  | `D200`     | `unnecessary-multiline-docstring`                   | `pedantic`    | `formatting`  |
  | `D205`     | `incorrect-blank-line-after-docstring-summary`      | `pedantic`    | `formatting`  |
  | `D209`     | `missing-newline-after-last-docstring-paragraph`    | `pedantic`    | `formatting`  |
  | `D212`     | `multiline-docstring-summary-on-separate-line`      | `pedantic`    | `formatting`  |
  | `D213`     | `multiline-docstring-summary-on-first-line`         | `pedantic`    | `formatting`  |
  | `D400`     | `docstring-summary-without-period`                  | `pedantic`    | `restriction` |
  | `D401`     | `non-imperative-docstring-summary`                  | `pedantic`    | `restriction` |
  | `D403`     | `docstring-starts-with-lowercase-letter`            | `pedantic`    | `restriction` |
  | `D404`     | `docstring-starts-with-this`                        | `pedantic`    | `restriction` |
  | `D405`     | `incorrectly-capitalized-docstring-section-name`    | `pedantic`    | `restriction` |
  | `D412`     | `extra-blank-line-before-docstring-section-content` | `pedantic`    | `formatting`  |
  | `D413`     | `missing-blank-line-after-last-docstring-section`   | `pedantic`    | `formatting`  |
  | `D415`     | `docstring-summary-without-terminal-punctuation`    | `pedantic`    | `restriction` |
  | `D418`     | `overload-with-docstring`                           | `pedantic`    | `restriction` |
  | `D420`     | `incorrect-docstring-section-order`                 | `pedantic`    | `restriction` |
  | `D421`     | `property-docstring-starts-with-verb`               | `pedantic`    | `restriction` |
  | `DJ003`    | `django-locals-in-render-function`                  | `security`    | `pedantic`    |
  | `DJ006`    | `django-exclude-with-model-form`                    | `security`    | `pedantic`    |
  | `DJ007`    | `django-all-with-model-form`                        | `security`    | `pedantic`    |
  | `DJ008`    | `django-model-without-dunder-str`                   | `style`       | `pedantic`    |
  | `DOC201`   | `missing-docstring-returns-section`                 | `pedantic`    | `restriction` |
  | `DOC402`   | `missing-docstring-yields-section`                  | `pedantic`    | `restriction` |
  | `DOC501`   | `undocumented-raised-exception`                     | `pedantic`    | `restriction` |
  | `DTZ001`   | `call-datetime-without-tzinfo`                      | `pedantic`    | `restriction` |
  | `DTZ005`   | `call-datetime-now-without-tzinfo`                  | `pedantic`    | `restriction` |
  | `DTZ006`   | `call-datetime-fromtimestamp`                       | `pedantic`    | `restriction` |
  | `DTZ007`   | `call-datetime-strptime-without-zone`               | `pedantic`    | `restriction` |
  | `DTZ011`   | `call-date-today`                                   | `pedantic`    | `restriction` |
  | `DTZ012`   | `call-date-fromtimestamp`                           | `pedantic`    | `restriction` |
  | `DTZ901`   | `datetime-min-max`                                  | `pedantic`    | `restriction` |
  | `E266`     | `multiple-leading-hashes-for-block-comment`         | `pedantic`    | `formatting`  |
  | `E713`     | `not-in-test`                                       | `pedantic`    | `complexity`  |
  | `E714`     | `not-is-test`                                       | `pedantic`    | `complexity`  |
  | `EXE004`   | `shebang-leading-whitespace`                        | `correctness` | `suspicious`  |
  | `F403`     | `star-import`                                       | `restriction` | `pedantic`    |
  | `F405`     | `possibly-undefined-name-with-star-import`          | `restriction` | `pedantic`    |
  | `FBT001`   | `boolean-annotated-positional-parameter`            | `pedantic`    | `restriction` |
  | `FBT002`   | `boolean-positional-parameter-default`              | `pedantic`    | `restriction` |
  | `FBT003`   | `boolean-positional-value-in-call`                  | `pedantic`    | `restriction` |
  | `FIX001`   | `line-contains-fixme`                               | `pedantic`    | `restriction` |
  | `FIX002`   | `line-contains-todo`                                | `pedantic`    | `restriction` |
  | `FIX003`   | `line-contains-xxx`                                 | `pedantic`    | `restriction` |
  | `FIX004`   | `line-contains-hack`                                | `pedantic`    | `restriction` |
  | `FURB129`  | `readlines-in-for`                                  | `complexity`  | `performance` |
  | `FURB145`  | `slice-copy`                                        | `style`       | `complexity`  |
  | `FURB154`  | `consecutive-global-or-nonlocal-statements`         | `formatting`  | `restriction` |
  | `FURB192`  | `sorted-min-max`                                    | `complexity`  | `performance` |
  | `G202`     | `logging-redundant-exc-info`                        | `style`       | `complexity`  |
  | `I002`     | `missing-required-import`                           | `pedantic`    | `restriction` |
  | `ICN002`   | `banned-import-alias`                               | `pedantic`    | `restriction` |
  | `ICN003`   | `banned-import-from`                                | `pedantic`    | `restriction` |
  | `ISC001`   | `single-line-implicit-string-concatenation`         | `restriction` | `pedantic`    |
  | `ISC002`   | `multi-line-implicit-string-concatenation`          | `formatting`  | `restriction` |
  | `PD003`    | `pandas-use-of-dot-is-null`                         | `style`       | `pedantic`    |
  | `PD004`    | `pandas-use-of-dot-not-null`                        | `style`       | `pedantic`    |
  | `PGH003`   | `blanket-type-ignore`                               | `restriction` | `pedantic`    |
  | `PIE804`   | `unnecessary-dict-kwargs`                           | `style`       | `complexity`  |
  | `PIE807`   | `reimplemented-container-builtin`                   | `complexity`  | `style`       |
  | `PLC0414`  | `useless-import-alias`                              | `complexity`  | `pedantic`    |
  | `PLC2401`  | `non-ascii-name`                                    | `pedantic`    | `restriction` |
  | `PLC2403`  | `non-ascii-import-name`                             | `pedantic`    | `restriction` |
  | `PLE0302`  | `unexpected-special-method-signature`               | `pedantic`    | `suspicious`  |
  | `PLE2514`  | `unescaped-null-character`                          | `suspicious`  | `correctness` |
  | `PLR0202`  | `non-decorator-classmethod`                         | `style`       | `complexity`  |
  | `PLR0203`  | `non-decorator-staticmethod`                        | `style`       | `complexity`  |
  | `PLR0904`  | `too-many-public-methods`                           | `pedantic`    | `restriction` |
  | `PLR0911`  | `too-many-return-statements`                        | `pedantic`    | `restriction` |
  | `PLR0912`  | `too-many-branches`                                 | `pedantic`    | `restriction` |
  | `PLR0913`  | `too-many-parameters`                               | `pedantic`    | `restriction` |
  | `PLR0914`  | `too-many-locals`                                   | `pedantic`    | `restriction` |
  | `PLR0915`  | `too-many-statements`                               | `pedantic`    | `restriction` |
  | `PLR0916`  | `too-many-boolean-expressions`                      | `pedantic`    | `restriction` |
  | `PLR0917`  | `too-many-positional-parameters`                    | `pedantic`    | `restriction` |
  | `PLR1702`  | `too-many-nested-blocks`                            | `pedantic`    | `restriction` |
  | `PLW0120`  | `useless-else-on-loop`                              | `suspicious`  | `complexity`  |
  | `PLW0717`  | `too-many-statements-in-try-clause`                 | `pedantic`    | `restriction` |
  | `PLW1514`  | `unspecified-encoding`                              | `pedantic`    | `suspicious`  |
  | `PT001`    | `pytest-fixture-incorrect-parentheses-style`        | `pedantic`    | `restriction` |
  | `PT003`    | `pytest-extraneous-scope-function`                  | `pedantic`    | `complexity`  |
  | `PT006`    | `pytest-parametrize-names-wrong-type`               | `pedantic`    | `restriction` |
  | `PT007`    | `pytest-parametrize-values-wrong-type`              | `pedantic`    | `restriction` |
  | `PT016`    | `pytest-fail-without-message`                       | `pedantic`    | `restriction` |
  | `PT018`    | `pytest-composite-assertion`                        | `pedantic`    | `restriction` |
  | `PT023`    | `pytest-incorrect-mark-parentheses-style`           | `pedantic`    | `restriction` |
  | `PT028`    | `pytest-parameter-with-default-value`               | `suspicious`  | `pedantic`    |
  | `PTH201`   | `path-constructor-current-directory`                | `pedantic`    | `complexity`  |
  | `PYI001`   | `public-type-var-in-stub`                           | `style`       | `suspicious`  |
  | `PYI032`   | `any-eq-ne-annotation`                              | `style`       | `suspicious`  |
  | `PYI061`   | `redundant-none-literal`                            | `style`       | `complexity`  |
  | `RSE102`   | `unnecessary-paren-on-raise-exception`              | `pedantic`    | `restriction` |
  | `RUF001`   | `ambiguous-unicode-character-string`                | `security`    | `pedantic`    |
  | `RUF002`   | `ambiguous-unicode-character-docstring`             | `security`    | `pedantic`    |
  | `RUF003`   | `ambiguous-unicode-character-comment`               | `security`    | `pedantic`    |
  | `RUF021`   | `unclear-boolean-precedence`                        | `pedantic`    | `style`       |
  | `RUF031`   | `incorrectly-parenthesized-tuple-in-subscript`      | `pedantic`    | `restriction` |
  | `RUF041`   | `unnecessary-nested-literal`                        | `style`       | `complexity`  |
  | `RUF047`   | `needless-else`                                     | `style`       | `complexity`  |
  | `RUF067`   | `non-empty-init-module`                             | `pedantic`    | `restriction` |
  | `RUF069`   | `float-equality-comparison`                         | `suspicious`  | `pedantic`    |
  | `RUF105`   | `noqa-comments`                                     | `pedantic`    | `style`       |
  | `RUF201`   | `rule-codes-in-selectors`                           | `pedantic`    | `style`       |
  | `S102`     | `exec`                                              | `security`    | `pedantic`    |
  | `S103`     | `bad-file-permissions`                              | `security`    | `pedantic`    |
  | `S104`     | `hardcoded-bind-all-interfaces`                     | `security`    | `pedantic`    |
  | `S105`     | `hardcoded-password-string`                         | `security`    | `pedantic`    |
  | `S106`     | `hardcoded-password-argument`                       | `security`    | `pedantic`    |
  | `S107`     | `hardcoded-password-parameter-default`              | `security`    | `pedantic`    |
  | `S108`     | `hardcoded-temp-file`                               | `security`    | `pedantic`    |
  | `S113`     | `request-without-timeout`                           | `security`    | `pedantic`    |
  | `S201`     | `flask-debug-true`                                  | `security`    | `pedantic`    |
  | `S202`     | `tarfile-unsafe-members`                            | `security`    | `pedantic`    |
  | `S301`     | `suspicious-pickle-usage`                           | `security`    | `pedantic`    |
  | `S302`     | `suspicious-marshal-usage`                          | `security`    | `pedantic`    |
  | `S303`     | `suspicious-insecure-hash-usage`                    | `security`    | `pedantic`    |
  | `S304`     | `suspicious-insecure-cipher-usage`                  | `security`    | `pedantic`    |
  | `S305`     | `suspicious-insecure-cipher-mode-usage`             | `security`    | `pedantic`    |
  | `S306`     | `suspicious-mktemp-usage`                           | `security`    | `suspicious`  |
  | `S307`     | `eval`                                              | `security`    | `pedantic`    |
  | `S308`     | `suspicious-mark-safe-usage`                        | `security`    | `pedantic`    |
  | `S310`     | `suspicious-url-open-usage`                         | `security`    | `pedantic`    |
  | `S311`     | `suspicious-non-cryptographic-random-usage`         | `security`    | `restriction` |
  | `S312`     | `suspicious-telnetlib-usage`                        | `security`    | `pedantic`    |
  | `S313`     | `suspicious-xmlc-element-tree-usage`                | `security`    | `pedantic`    |
  | `S314`     | `suspicious-xml-element-tree-usage`                 | `security`    | `pedantic`    |
  | `S315`     | `suspicious-xml-expat-reader-usage`                 | `security`    | `pedantic`    |
  | `S316`     | `suspicious-xml-expat-builder-usage`                | `security`    | `pedantic`    |
  | `S317`     | `suspicious-xml-sax-usage`                          | `security`    | `pedantic`    |
  | `S318`     | `suspicious-xml-mini-dom-usage`                     | `security`    | `pedantic`    |
  | `S319`     | `suspicious-xml-pull-dom-usage`                     | `security`    | `pedantic`    |
  | `S321`     | `suspicious-ftplib-usage`                           | `security`    | `pedantic`    |
  | `S323`     | `suspicious-unverified-context-usage`               | `security`    | `suspicious`  |
  | `S324`     | `hashlib-insecure-hash-function`                    | `security`    | `pedantic`    |
  | `S401`     | `suspicious-telnetlib-import`                       | `security`    | `suspicious`  |
  | `S402`     | `suspicious-ftplib-import`                          | `security`    | `restriction` |
  | `S403`     | `suspicious-pickle-import`                          | `security`    | `restriction` |
  | `S404`     | `suspicious-subprocess-import`                      | `security`    | `restriction` |
  | `S405`     | `suspicious-xml-etree-import`                       | `security`    | `restriction` |
  | `S406`     | `suspicious-xml-sax-import`                         | `security`    | `restriction` |
  | `S407`     | `suspicious-xml-expat-import`                       | `security`    | `restriction` |
  | `S408`     | `suspicious-xml-minidom-import`                     | `security`    | `restriction` |
  | `S409`     | `suspicious-xml-pulldom-import`                     | `security`    | `restriction` |
  | `S411`     | `suspicious-xmlrpc-import`                          | `security`    | `restriction` |
  | `S412`     | `suspicious-httpoxy-import`                         | `security`    | `restriction` |
  | `S413`     | `suspicious-pycrypto-import`                        | `security`    | `restriction` |
  | `S415`     | `suspicious-pyghmi-import`                          | `security`    | `restriction` |
  | `S501`     | `request-with-no-cert-validation`                   | `security`    | `suspicious`  |
  | `S502`     | `ssl-insecure-version`                              | `security`    | `suspicious`  |
  | `S503`     | `ssl-with-bad-defaults`                             | `security`    | `suspicious`  |
  | `S504`     | `ssl-with-no-version`                               | `security`    | `suspicious`  |
  | `S505`     | `weak-cryptographic-key`                            | `security`    | `suspicious`  |
  | `S506`     | `unsafe-yaml-load`                                  | `security`    | `suspicious`  |
  | `S507`     | `ssh-no-host-key-verification`                      | `security`    | `suspicious`  |
  | `S508`     | `snmp-insecure-version`                             | `security`    | `suspicious`  |
  | `S509`     | `snmp-weak-cryptography`                            | `security`    | `suspicious`  |
  | `S601`     | `paramiko-call`                                     | `security`    | `pedantic`    |
  | `S602`     | `subprocess-popen-with-shell-equals-true`           | `security`    | `pedantic`    |
  | `S603`     | `subprocess-without-shell-equals-true`              | `security`    | `pedantic`    |
  | `S604`     | `call-with-shell-equals-true`                       | `security`    | `pedantic`    |
  | `S605`     | `start-process-with-a-shell`                        | `security`    | `pedantic`    |
  | `S606`     | `start-process-with-no-shell`                       | `security`    | `pedantic`    |
  | `S607`     | `start-process-with-partial-path`                   | `security`    | `pedantic`    |
  | `S608`     | `suspicious-sql-string-construction`                | `security`    | `pedantic`    |
  | `S609`     | `unix-command-wildcard-injection`                   | `security`    | `pedantic`    |
  | `S610`     | `django-extra`                                      | `security`    | `pedantic`    |
  | `S611`     | `django-raw-sql`                                    | `security`    | `pedantic`    |
  | `S612`     | `logging-config-insecure-listen`                    | `security`    | `pedantic`    |
  | `S701`     | `jinja2-autoescape-false`                           | `security`    | `pedantic`    |
  | `S702`     | `mako-templates`                                    | `security`    | `pedantic`    |
  | `S704`     | `unsafe-markup-use`                                 | `security`    | `pedantic`    |
  | `SIM102`   | `collapsible-if`                                    | `complexity`  | `style`       |
  | `SIM114`   | `if-with-identical-branches`                        | `suspicious`  | `style`       |
  | `SIM118`   | `in-dict-keys`                                      | `complexity`  | `pedantic`    |
  | `SIM222`   | `expr-or-true`                                      | `correctness` | `complexity`  |
  | `SIM223`   | `expr-and-false`                                    | `correctness` | `complexity`  |
  | `SIM910`   | `dict-get-with-none-default`                        | `pedantic`    | `complexity`  |
  | `TD001`    | `invalid-todo-tag`                                  | `pedantic`    | `restriction` |
  | `TD002`    | `missing-todo-author`                               | `pedantic`    | `restriction` |
  | `TD003`    | `missing-todo-link`                                 | `pedantic`    | `restriction` |
  | `TD004`    | `missing-todo-colon`                                | `pedantic`    | `restriction` |
  | `TD005`    | `missing-todo-description`                          | `pedantic`    | `restriction` |
  | `TD006`    | `invalid-todo-capitalization`                       | `pedantic`    | `restriction` |
  | `TD007`    | `missing-space-after-todo-colon`                    | `pedantic`    | `formatting`  |
  | `UP001`    | `useless-metaclass-type`                            | `style`       | `complexity`  |
  | `UP003`    | `type-of-primitive`                                 | `style`       | `complexity`  |
  | `UP007`    | `non-pep604-annotation-union`                       | `style`       | `complexity`  |
  | `UP008`    | `redundant-super-arguments`                         | `style`       | `complexity`  |
  | `UP011`    | `lru-cache-call-without-arguments`                  | `style`       | `complexity`  |
  | `UP013`    | `functional-typed-dict`                             | `pedantic`    | `style`       |
  | `UP015`    | `redundant-open-modes`                              | `pedantic`    | `complexity`  |
  | `UP018`    | `unnecessary-literal-constructor`                   | `style`       | `complexity`  |
  | `UP028`    | `yield-in-for-loop`                                 | `style`       | `complexity`  |
  | `UP031`    | `printf-string-formatting`                          | `style`       | `complexity`  |
  | `UP033`    | `lru-cache-with-maxsize-none`                       | `style`       | `complexity`  |
  | `UP037`    | `quoted-annotation`                                 | `correctness` | `complexity`  |
  | `UP039`    | `unnecessary-class-parentheses`                     | `style`       | `formatting`  |
  | `UP045`    | `non-pep604-annotation-optional`                    | `style`       | `complexity`  |
  | `UP050`    | `useless-class-metaclass-type`                      | `correctness` | `complexity`  |
  | —          | `tarfile-ignore-zeros-true`                         | `security`    | `pedantic`    |

    </details>

- \[`flake8-comprehensions`] Split `reversed(sorted(...))` out of `C413` in preview ([#&#8203;31727](https://github.com/astral-sh/ruff/pull/31727))

- \[`flake8-comprehensions`] Split `sum`, `min`, and `max` out of `C419` ([#&#8203;31731](https://github.com/astral-sh/ruff/pull/31731))

- \[`ruff`] Restrict `RUF038` to type definitions ([#&#8203;31665](https://github.com/astral-sh/ruff/pull/31665))

##### Bug fixes

- Discard stale lexer errors when re-lexing a logical line ([#&#8203;31671](https://github.com/astral-sh/ruff/pull/31671))
- Keep comments before a mapping capture stable across formatting passes ([#&#8203;31754](https://github.com/astral-sh/ruff/pull/31754))
- Preserve implicit parentheses when re-lexing a logical line ([#&#8203;31815](https://github.com/astral-sh/ruff/pull/31815))
- Recognize `elif TYPE_CHECKING` clauses as type-checking blocks ([#&#8203;31841](https://github.com/astral-sh/ruff/pull/31841))
- Reject parenthesized operands in complex match patterns ([#&#8203;31844](https://github.com/astral-sh/ruff/pull/31844))
- \[`pyupgrade`] Avoid diagnostics for `TypeVar`s with unpacked keywords (`UP040`, `UP046`, `UP047`) ([#&#8203;31961](https://github.com/astral-sh/ruff/pull/31961))
- \[`refurb`] Ignore async functions for `FURB118` ([#&#8203;31803](https://github.com/astral-sh/ruff/pull/31803))
- \[`ruff`] Avoid turning a `__all__` tuple into a parenthesized expression (`RUF068`) ([#&#8203;30274](https://github.com/astral-sh/ruff/pull/30274))

##### Performance

- Avoid quadratic comment placement by sharing parser tokens ([#&#8203;31976](https://github.com/astral-sh/ruff/pull/31976))
- Avoid rescanning comprehension filters when placing comments ([#&#8203;31981](https://github.com/astral-sh/ruff/pull/31981))
- Allow the compiler to inline `walk_expr` into visitors ([#&#8203;31938](https://github.com/astral-sh/ruff/pull/31938), [#&#8203;31939](https://github.com/astral-sh/ruff/pull/31939))
- Lex numeric literals as ASCII bytes ([#&#8203;31966](https://github.com/astral-sh/ruff/pull/31966))
- Reuse parser tokens to place comments around names and strings ([#&#8203;31980](https://github.com/astral-sh/ruff/pull/31980))
- Simplify comment placement using shared parser tokens ([#&#8203;31989](https://github.com/astral-sh/ruff/pull/31989))

##### Documentation

- Update categorization guidelines ([#&#8203;31707](https://github.com/astral-sh/ruff/pull/31707))
- \[`flake8-simplify`] Fix misleading example (`SIM107`) ([#&#8203;26973](https://github.com/astral-sh/ruff/pull/26973))

##### Contributors

- [@&#8203;charliermarsh](https://github.com/charliermarsh)
- [@&#8203;MichaReiser](https://github.com/MichaReiser)
- [@&#8203;Joosboy](https://github.com/Joosboy)
- [@&#8203;lerebear](https://github.com/lerebear)
- [@&#8203;shehryaur](https://github.com/shehryaur)
- [@&#8203;ntBre](https://github.com/ntBre)
- [@&#8203;PCTEJA](https://github.com/PCTEJA)
- [@&#8203;buhanec](https://github.com/buhanec)

### [`v0.17.7`](https://github.com/astral-sh/ruff/blob/HEAD/CHANGELOG.md#0177)

[Compare Source](https://github.com/astral-sh/ruff/compare/0.17.6...0.17.7)

Released on 2026-12-10.

##### Preview features

- Support PEP 723 inline script configuration ([#&#8203;29768](https://github.com/astral-sh/ruff/pull/29768), [#&#8203;30607](https://github.com/astral-sh/ruff/pull/30607), [#&#8203;30835](https://github.com/astral-sh/ruff/pull/30835), [#&#8203;30836](https://github.com/astral-sh/ruff/pull/30836), [#&#8203;30584](https://github.com/astral-sh/ruff/pull/30584), [#&#8203;30615](https://github.com/astral-sh/ruff/pull/30615), [#&#8203;30609](https://github.com/astral-sh/ruff/pull/30609))
- \[`pedantic`] Implement `empty-percent-format-cell` ([#&#8203;31156](https://github.com/astral-sh/ruff/pull/31156))
- \[`pycodestyle`] Use the `indent-width` setting in `E111` and `E114` ([#&#8203;28305](https://github.com/astral-sh/ruff/pull/28305))

##### Bug fixes

- Escape diagnostic messages and paths in GitHub Actions and Azure Pipelines output ([#&#8203;30831](https://github.com/astral-sh/ruff/pull/30831))
- Fix unpacking operands in Python 3.15 dict comprehensions and generators ([#&#8203;30881](https://github.com/astral-sh/ruff/pull/30881))
- \[`flake8-pie`] Preserve parentheses when simplifying nested dictionary unpacking (`PIE804`) ([#&#8203;30629](https://github.com/astral-sh/ruff/pull/30629))
- Reject invalid unpacking when only the left operand is parenthesized ([#&#8203;30889](https://github.com/astral-sh/ruff/pull/30889))
- Report missing parentheses around `yield` and generator expressions ([#&#8203;31192](https://github.com/astral-sh/ruff/pull/31192))
- Rescan after a file event queue overflow in `ruff check --watch` ([#&#8203;31373](https://github.com/astral-sh/ruff/pull/31373))
- Retain global preview mode in Ruff settings and the server ([#&#8203;30576](https://github.com/astral-sh/ruff/pull/30576))
- \[`ruff`] Skip unused suppression checks when a file fails to parse (`RUF100`) ([#&#8203;31422](https://github.com/astral-sh/ruff/pull/31422))
- Sort parser diagnostics before merging them with lexer errors ([#&#8203;31636](https://github.com/astral-sh/ruff/pull/31636))
- \[`fastapi`] Don't depend on other fixes being applied (`FAST002`) ([#&#8203;29678](https://github.com/astral-sh/ruff/pull/29678))
- \[`flake8-bugbear`] Detect jumps in nested branches (`B012`) ([#&#8203;30421](https://github.com/astral-sh/ruff/pull/30421))
- \[`flake8-bugbear`] Preserve non-name exception expressions in fix (`B014`) ([#&#8203;31587](https://github.com/astral-sh/ruff/pull/31587))
- \[`isort`] Ignore trailing comma when splitting aliased imports (`I001`) ([#&#8203;29693](https://github.com/astral-sh/ruff/pull/29693))
- \[`pep8-naming`] Allow trailing underscores in class names (`N801`) ([#&#8203;31130](https://github.com/astral-sh/ruff/pull/31130))
- \[`pydoclint`] Stop parsing parameters at unknown NumPy and Google section headings (`DOC102`) ([#&#8203;30148](https://github.com/astral-sh/ruff/pull/30148))
- \[`pyflakes`] Report loop variables in nested branches shadowing imports (`F402`) ([#&#8203;30937](https://github.com/astral-sh/ruff/pull/30937))
- \[`pylint`] Allow `global` statements that skip an enclosing binding (`PLW0602`) ([#&#8203;29832](https://github.com/astral-sh/ruff/pull/29832))
- \[`pylint`] Check additional comprehension clauses (`PLR1736`) ([#&#8203;30320](https://github.com/astral-sh/ruff/pull/30320))
- \[`pylint`] Handle chained assignments in `eq-without-hash` (`PLW1641`) ([#&#8203;30991](https://github.com/astral-sh/ruff/pull/30991))
- \[`ruff`] Honor `noqa` suppressions for `needless-else` (`RUF047`) ([#&#8203;29671](https://github.com/astral-sh/ruff/pull/29671))
- \[`ruff`] Avoid flagging assignments inside `with` when the `yield` is outside (`RUF070`) ([#&#8203;31054](https://github.com/astral-sh/ruff/pull/31054))
- \[`pylint`] Flag `from` imports that resolve to the current module (`PLW0406`) ([#&#8203;31034](https://github.com/astral-sh/ruff/pull/31034))

##### Rule changes

- Recognize `frozendict.fromkeys` as immutable (`B008`, `B039`, `RUF009`) ([#&#8203;30890](https://github.com/astral-sh/ruff/pull/30890))

- \[`fastapi`] Avoid false positive for `Depends` shortcut (`FAST003`) ([#&#8203;30570](https://github.com/astral-sh/ruff/pull/30570))

- \[`ruff`] Clarify that `invalid-rule-code` also applies to rule names (`RUF102`) ([#&#8203;30657](https://github.com/astral-sh/ruff/pull/30657))

- Improve the names of 196 lint rules ([#&#8203;30465](https://github.com/astral-sh/ruff/pull/30465), [#&#8203;30471](https://github.com/astral-sh/ruff/pull/30471), [#&#8203;30475](https://github.com/astral-sh/ruff/pull/30475), [#&#8203;30476](https://github.com/astral-sh/ruff/pull/30476), [#&#8203;30477](https://github.com/astral-sh/ruff/pull/30477), [#&#8203;30479](https://github.com/astral-sh/ruff/pull/30479), [#&#8203;30482](https://github.com/astral-sh/ruff/pull/30482), [#&#8203;30544](https://github.com/astral-sh/ruff/pull/30544), [#&#8203;30660](https://github.com/astral-sh/ruff/pull/30660))

    <details markdown="1">
    <summary>Renamed rules</summary>

  | Code       | Old name                                            | New name                                                |
  | ---------- | --------------------------------------------------- | ------------------------------------------------------- |
  | `A002`     | `builtin-argument-shadowing`                        | `builtin-parameter-shadowing`                           |
  | `A006`     | `builtin-lambda-argument-shadowing`                 | `builtin-lambda-parameter-shadowing`                    |
  | `ANN001`   | `missing-type-function-argument`                    | `unannotated-parameter`                                 |
  | `ANN002`   | `missing-type-args`                                 | `unannotated-args`                                      |
  | `ANN003`   | `missing-type-kwargs`                               | `unannotated-kwargs`                                    |
  | `ANN201`   | `missing-return-type-public-function`               | `missing-return-annotation-for-public-function`         |
  | `ANN202`   | `missing-return-type-private-function`              | `missing-return-annotation-for-private-function`        |
  | `ANN204`   | `missing-return-type-special-method`                | `missing-return-annotation-for-special-method`          |
  | `ANN205`   | `missing-return-type-static-method`                 | `missing-return-annotation-for-static-method`           |
  | `ANN206`   | `missing-return-type-class-method`                  | `missing-return-annotation-for-class-method`            |
  | `ARG001`   | `unused-function-argument`                          | `unused-function-parameter`                             |
  | `ARG002`   | `unused-method-argument`                            | `unused-method-parameter`                               |
  | `ARG003`   | `unused-class-method-argument`                      | `unused-class-method-parameter`                         |
  | `ARG004`   | `unused-static-method-argument`                     | `unused-static-method-parameter`                        |
  | `ARG005`   | `unused-lambda-argument`                            | `unused-lambda-parameter`                               |
  | `ASYNC105` | `trio-sync-call`                                    | `trio-call-not-awaited`                                 |
  | `ASYNC240` | `blocking-path-method-in-async-function`            | `blocking-path-call-in-async-function`                  |
  | `B005`     | `strip-with-multi-characters`                       | `strip-with-duplicate-characters`                       |
  | `B006`     | `mutable-argument-default`                          | `mutable-parameter-default`                             |
  | `B008`     | `function-call-in-default-argument`                 | `function-call-in-parameter-default`                    |
  | `B009`     | `get-attr-with-constant`                            | `getattr-with-constant`                                 |
  | `B010`     | `set-attr-with-constant`                            | `setattr-with-constant`                                 |
  | `B017`     | `assert-raises-exception`                           | `assert-raises-exception-or-base-exception`             |
  | `B026`     | `star-arg-unpacking-after-keyword-arg`              | `star-arg-after-keyword`                                |
  | `B034`     | `re-sub-positional-args`                            | `re-sub-positional-arguments`                           |
  | `B043`     | `del-attr-with-constant`                            | `delattr-with-constant`                                 |
  | `BLE001`   | `blind-except`                                      | `catch-exception-or-base-exception`                     |
  | `COM819`   | `prohibited-trailing-comma`                         | `unnecessary-trailing-comma`                            |
  | `D201`     | `blank-line-before-function`                        | `blank-line-before-function-docstring`                  |
  | `D202`     | `blank-line-after-function`                         | `blank-line-after-function-docstring`                   |
  | `D203`     | `incorrect-blank-line-before-class`                 | `incorrect-blank-line-before-class-docstring`           |
  | `D204`     | `incorrect-blank-line-after-class`                  | `incorrect-blank-line-after-class-docstring`            |
  | `D205`     | `missing-blank-line-after-summary`                  | `incorrect-blank-line-after-docstring-summary`          |
  | `D207`     | `under-indentation`                                 | `under-indented-docstring-line`                         |
  | `D208`     | `over-indentation`                                  | `over-indented-docstring-line`                          |
  | `D209`     | `new-line-after-last-paragraph`                     | `missing-newline-after-last-docstring-paragraph`        |
  | `D210`     | `surrounding-whitespace`                            | `whitespace-around-docstring-text`                      |
  | `D211`     | `blank-line-before-class`                           | `blank-line-before-class-docstring`                     |
  | `D212`     | `multi-line-summary-first-line`                     | `multiline-docstring-summary-on-separate-line`          |
  | `D213`     | `multi-line-summary-second-line`                    | `multiline-docstring-summary-on-first-line`             |
  | `D214`     | `overindented-section`                              | `over-indented-docstring-section`                       |
  | `D215`     | `overindented-section-underline`                    | `over-indented-docstring-section-underline`             |
  | `D300`     | `triple-single-quotes`                              | `unconventional-docstring-quotes`                       |
  | `D400`     | `missing-trailing-period`                           | `docstring-summary-without-period`                      |
  | `D401`     | `non-imperative-mood`                               | `non-imperative-docstring-summary`                      |
  | `D403`     | `first-word-uncapitalized`                          | `docstring-starts-with-lowercase-letter`                |
  | `D405`     | `non-capitalized-section-name`                      | `incorrectly-capitalized-docstring-section-name`        |
  | `D406`     | `missing-new-line-after-section-name`               | `missing-newline-after-docstring-section-name`          |
  | `D407`     | `missing-dashed-underline-after-section`            | `missing-docstring-section-underline`                   |
  | `D408`     | `missing-section-underline-after-name`              | `blank-line-before-docstring-section-underline`         |
  | `D409`     | `mismatched-section-underline-length`               | `incorrect-docstring-section-underline-length`          |
  | `D410`     | `no-blank-line-after-section`                       | `missing-blank-line-after-docstring-section`            |
  | `D411`     | `no-blank-line-before-section`                      | `missing-blank-line-before-docstring-section`           |
  | `D412`     | `blank-lines-between-header-and-content`            | `extra-blank-line-before-docstring-section-content`     |
  | `D413`     | `missing-blank-line-after-last-section`             | `missing-blank-line-after-last-docstring-section`       |
  | `D415`     | `missing-terminal-punctuation`                      | `docstring-summary-without-terminal-punctuation`        |
  | `D416`     | `missing-section-name-colon`                        | `docstring-section-name-without-colon`                  |
  | `D417`     | `undocumented-param`                                | `undocumented-parameter`                                |
  | `D420`     | `incorrect-section-order`                           | `incorrect-docstring-section-order`                     |
  | `DOC102`   | `docstring-extraneous-parameter`                    | `extraneous-docstring-parameter`                        |
  | `DOC201`   | `docstring-missing-returns`                         | `missing-docstring-returns-section`                     |
  | `DOC202`   | `docstring-extraneous-returns`                      | `extraneous-docstring-returns-section`                  |
  | `DOC402`   | `docstring-missing-yields`                          | `missing-docstring-yields-section`                      |
  | `DOC403`   | `docstring-extraneous-yields`                       | `extraneous-docstring-yields-section`                   |
  | `DOC501`   | `docstring-missing-exception`                       | `undocumented-raised-exception`                         |
  | `DOC502`   | `docstring-extraneous-exception`                    | `extraneous-docstring-exception`                        |
  | `E211`     | `whitespace-before-parameters`                      | `whitespace-before-open-bracket`                        |
  | `E251`     | `unexpected-spaces-around-keyword-parameter-equals` | `unexpected-spaces-around-argument-or-parameter-equals` |
  | `E301`     | `blank-line-between-methods`                        | `missing-blank-line-before-method`                      |
  | `E302`     | `blank-lines-top-level`                             | `missing-blank-lines-before-top-level-definition`       |
  | `E305`     | `blank-lines-after-function-or-class`               | `missing-blank-lines-after-top-level-definition`        |
  | `E306`     | `blank-lines-before-nested-definition`              | `missing-blank-line-before-nested-definition`           |
  | `EM101`    | `raw-string-in-exception`                           | `string-literal-in-exception`                           |
  | `EM103`    | `dot-format-in-exception`                           | `str-format-in-exception`                               |
  | `EXE001`   | `shebang-not-executable`                            | `non-executable-file-with-shebang`                      |
  | `EXE002`   | `shebang-missing-executable-file`                   | `executable-file-without-shebang`                       |
  | `F403`     | `undefined-local-with-import-star`                  | `star-import`                                           |
  | `F405`     | `undefined-local-with-import-star-usage`            | `possibly-undefined-name-with-star-import`              |
  | `F406`     | `undefined-local-with-nested-import-star-usage`     | `non-module-level-star-import`                          |
  | `F501`     | `percent-format-invalid-format`                     | `percent-format-invalid-syntax`                         |
  | `F504`     | `percent-format-extra-named-arguments`              | `percent-format-unused-named-arguments`                 |
  | `F521`     | `string-dot-format-invalid-format`                  | `str-format-invalid-syntax`                             |
  | `F522`     | `string-dot-format-extra-named-arguments`           | `str-format-unused-keyword-arguments`                   |
  | `F523`     | `string-dot-format-extra-positional-arguments`      | `str-format-unused-positional-arguments`                |
  | `F524`     | `string-dot-format-missing-arguments`               | `str-format-missing-arguments`                          |
  | `F525`     | `string-dot-format-mixing-automatic`                | `str-format-mixed-placeholder-numbering`                |
  | `FBT001`   | `boolean-type-hint-positional-argument`             | `boolean-annotated-positional-parameter`                |
  | `FBT002`   | `boolean-default-value-positional-argument`         | `boolean-positional-parameter-default`                  |
  | `FLY002`   | `static-join-to-f-string`                           | `unnecessary-str-join`                                  |
  | `FURB101`  | `read-whole-file`                                   | `manual-path-read`                                      |
  | `FURB103`  | `write-whole-file`                                  | `manual-path-write`                                     |
  | `FURB110`  | `if-exp-instead-of-or-operator`                     | `if-expr-with-body-as-condition`                        |
  | `FURB116`  | `f-string-number-format`                            | `sliced-integer-base-conversion`                        |
  | `FURB152`  | `math-constant`                                     | `hardcoded-math-constant`                               |
  | `FURB154`  | `repeated-global`                                   | `consecutive-global-or-nonlocal-statements`             |
  | `G001`     | `logging-string-format`                             | `logging-str-format`                                    |
  | `G201`     | `logging-exc-info`                                  | `logging-error-with-exc-info`                           |
  | `INT001`   | `f-string-in-get-text-func-call`                    | `f-string-in-gettext-call`                              |
  | `INT002`   | `format-in-get-text-func-call`                      | `str-format-in-gettext-call`                            |
  | `INT003`   | `printf-in-get-text-func-call`                      | `printf-in-gettext-call`                                |
  | `LOG002`   | `invalid-get-logger-argument`                       | `file-path-as-logger-name`                              |
  | `LOG004`   | `log-exception-outside-except-handler`              | `logging-exception-outside-except-handler`              |
  | `LOG007`   | `exception-without-exc-info`                        | `logging-exception-with-falsy-exc-info`                 |
  | `LOG009`   | `undocumented-warn`                                 | `logging-warn-constant`                                 |
  | `LOG014`   | `exc-info-outside-except-handler`                   | `logging-exc-info-outside-except-handler`               |
  | `N801`     | `invalid-class-name`                                | `non-camel-case-class-name`                             |
  | `N802`     | `invalid-function-name`                             | `non-lowercase-function-name`                           |
  | `N803`     | `invalid-argument-name`                             | `non-lowercase-parameter-name`                          |
  | `N804`     | `invalid-first-argument-name-for-class-method`      | `class-method-receiver-not-named-cls`                   |
  | `N805`     | `invalid-first-argument-name-for-method`            | `instance-method-receiver-not-named-self`               |
  | `N813`     | `camelcase-imported-as-lowercase`                   | `camel-case-imported-as-lowercase`                      |
  | `N814`     | `camelcase-imported-as-constant`                    | `camel-case-imported-as-constant`                       |
  | `N817`     | `camelcase-imported-as-acronym`                     | `camel-case-imported-as-acronym`                        |
  | `N818`     | `error-suffix-on-exception-name`                    | `exception-class-without-error-suffix`                  |
  | `PLE0211`  | `no-method-argument`                                | `method-without-parameters`                             |
  | `PLE1205`  | `logging-too-many-args`                             | `logging-too-many-arguments`                            |
  | `PLE1206`  | `logging-too-few-args`                              | `logging-too-few-arguments`                             |
  | `PLE1507`  | `invalid-envvar-value`                              | `invalid-getenv-key`                                    |
  | `PLE2510`  | `invalid-character-backspace`                       | `unescaped-backspace-character`                         |
  | `PLE2512`  | `invalid-character-sub`                             | `unescaped-substitute-character`                        |
  | `PLE2513`  | `invalid-character-esc`                             | `unescaped-escape-character`                            |
  | `PLE2514`  | `invalid-character-nul`                             | `unescaped-null-character`                              |
  | `PLE2515`  | `invalid-character-zero-width-space`                | `unescaped-zero-width-space-character`                  |
  | `PLR0202`  | `no-classmethod-decorator`                          | `non-decorator-classmethod`                             |
  | `PLR0203`  | `no-staticmethod-decorator`                         | `non-decorator-staticmethod`                            |
  | `PLR0913`  | `too-many-arguments`                                | `too-many-parameters`                                   |
  | `PLR0917`  | `too-many-positional-arguments`                     | `too-many-positional-parameters`                        |
  | `PLR1704`  | `redefined-argument-from-local`                     | `redefined-parameter-from-local`                        |
  | `PLR1708`  | `stop-iteration-return`                             | `raise-stop-iteration-in-generator`                     |
  | `PLR6301`  | `no-self-use`                                       | `unused-self`                                           |
  | `PLW0129`  | `assert-on-string-literal`                          | `assert-string-literal`                                 |
  | `PLW0211`  | `bad-staticmethod-argument`                         | `bad-staticmethod-parameter`                            |
  | `PLW2901`  | `redefined-loop-name`                               | `redefined-for-or-with-target`                          |
  | `PT002`    | `pytest-fixture-positional-args`                    | `pytest-fixture-positional-arguments`                   |
  | `PT019`    | `pytest-fixture-param-without-value`                | `pytest-fixture-parameter-without-value`                |
  | `PT026`    | `pytest-use-fixtures-without-parameters`            | `pytest-use-fixtures-without-arguments`                 |
  | `PT028`    | `pytest-parameter-with-default-argument`            | `pytest-parameter-with-default-value`                   |
  | `PYI001`   | `unprefixed-type-param`                             | `public-type-var-in-stub`                               |
  | `PYI003`   | `unrecognized-version-info-check`                   | `unrecognized-version-info-check-in-stub`               |
  | `PYI004`   | `patch-version-comparison`                          | `patch-version-comparison-in-stub`                      |
  | `PYI005`   | `wrong-tuple-length-version-comparison`             | `wrong-tuple-length-version-comparison-in-stub`         |
  | `PYI007`   | `unrecognized-platform-check`                       | `unrecognized-platform-check-in-stub`                   |
  | `PYI008`   | `unrecognized-platform-name`                        | `unrecognized-platform-name-in-stub`                    |
  | `PYI011`   | `typed-argument-default-in-stub`                    | `complex-default-for-annotated-parameter-in-stub`       |
  | `PYI012`   | `pass-in-class-body`                                | `pass-in-stub-class-body`                               |
  | `PYI014`   | `argument-default-in-stub`                          | `complex-default-for-unannotated-parameter-in-stub`     |
  | `PYI026`   | `type-alias-without-annotation`                     | `unannotated-type-alias-in-stub`                        |
  | `PYI050`   | `no-return-argument-annotation-in-stub`             | `parameter-annotated-with-no-return`                    |
  | `PYI051`   | `redundant-literal-union`                           | `literal-union-with-supertype`                          |
  | `PYI053`   | `string-or-bytes-too-long`                          | `string-or-bytes-too-long-in-stub`                      |
  | `PYI054`   | `numeric-literal-too-long`                          | `numeric-literal-too-long-in-stub`                      |
  | `PYI057`   | `byte-string-usage`                                 | `deprecated-byte-string-type`                           |
  | `PYI058`   | `generator-return-from-iter-method`                 | `iter-method-with-generator-return-annotation`          |
  | `RET505`   | `superfluous-else-return`                           | `unnecessary-else-after-return`                         |
  | `RET506`   | `superfluous-else-raise`                            | `unnecessary-else-after-raise`                          |
  | `RET507`   | `superfluous-else-continue`                         | `unnecessary-else-after-continue`                       |
  | `RET508`   | `superfluous-else-break`                            | `unnecessary-else-after-break`                          |
  | `RUF008`   | `mutable-dataclass-default`                         | `mutable-dataclass-field-default`                       |
  | `RUF009`   | `function-call-in-dataclass-default-argument`       | `function-call-in-dataclass-field-default`              |
  | `RUF021`   | `parenthesize-chained-operators`                    | `unclear-boolean-precedence`                            |
  | `RUF027`   | `missing-f-string-syntax`                           | `possibly-missing-f-string-prefix`                      |
  | `RUF034`   | `useless-if-else`                                   | `if-expr-with-identical-branches`                       |
  | `RUF040`   | `invalid-assert-message-literal-argument`           | `non-string-literal-as-assert-message`                  |
  | `RUF061`   | `legacy-form-pytest-raises`                         | `pytest-legacy-callable-form`                           |
  | `RUF100`   | `unused-noqa`                                       | `unused-suppression-comment`                            |
  | `RUF101`   | `redirected-noqa`                                   | `renamed-rule-in-suppression-comment`                   |
  | `RUF102`   | `invalid-rule-code`                                 | `unknown-rule-in-suppression-comment`                   |
  | `S102`     | `exec-builtin`                                      | `exec`                                                  |
  | `S106`     | `hardcoded-password-func-arg`                       | `hardcoded-password-argument`                           |
  | `S107`     | `hardcoded-password-default`                        | `hardcoded-password-parameter-default`                  |
  | `S307`     | `suspicious-eval-usage`                             | `eval`                                                  |
  | `S312`     | `suspicious-telnet-usage`                           | `suspicious-telnetlib-usage`                            |
  | `S321`     | `suspicious-ftp-lib-usage`                          | `suspicious-ftplib-usage`                               |
  | `S608`     | `hardcoded-sql-expression`                          | `suspicious-sql-string-construction`                    |
  | `SIM108`   | `if-else-block-instead-of-if-exp`                   | `if-else-assignment-to-same-variable`                   |
  | `SIM113`   | `enumerate-for-loop`                                | `manual-loop-counter`                                   |
  | `SIM114`   | `if-with-same-arms`                                 | `if-with-identical-branches`                            |
  | `SIM115`   | `open-file-with-context-handler`                    | `open-file-without-context-manager`                     |
  | `SIM212`   | `if-expr-with-twisted-arms`                         | `if-expr-with-negated-else-as-condition`                |
  | `T203`     | `p-print`                                           | `pprint`                                                |
  | `TC006`    | `runtime-cast-value`                                | `cast-with-unquoted-type`                               |
  | `TRY002`   | `raise-vanilla-class`                               | `raise-exception-or-base-exception`                     |
  | `TRY003`   | `raise-vanilla-args`                                | `raise-exception-with-message`                          |
  | `TRY400`   | `error-instead-of-exception`                        | `logging-error-instead-of-exception`                    |
  | `TRY401`   | `verbose-log-message`                               | `redundant-exception-in-logging-message`                |
  | `UP008`    | `super-call-with-parameters`                        | `redundant-super-arguments`                             |
  | `UP011`    | `lru-cache-without-parameters`                      | `lru-cache-call-without-arguments`                      |
  | `UP013`    | `convert-typed-dict-functional-to-class`            | `functional-typed-dict`                                 |
  | `UP014`    | `convert-named-tuple-functional-to-class`           | `functional-named-tuple`                                |
  | `UP018`    | `native-literals`                                   | `unnecessary-literal-constructor`                       |
  | `UP021`    | `replace-universal-newlines`                        | `subprocess-run-with-universal-newlines`                |
  | `UP022`    | `replace-stdout-stderr`                             | `subprocess-run-with-piped-stdout-and-stderr`           |
  | `UP030`    | `format-literals`                                   | `unnecessary-positional-str-format-indices`             |
  | `UP032`    | `f-string`                                          | `str-format`                                            |
  | `UP042`    | `replace-str-enum`                                  | `manual-str-enum`                                       |
  | `UP043`    | `unnecessary-default-type-args`                     | `unnecessary-default-type-arguments`                    |

    </details>

##### Performance

- Avoid per-character style lookups in diagnostic rendering ([#&#8203;30944](https://github.com/astral-sh/ruff/pull/30944))
- Avoid quadratic fingerprint generation in GitLab reports ([#&#8203;30724](https://github.com/astral-sh/ruff/pull/30724))
- Decode consecutive escapes in bytes literals without repeated searches ([#&#8203;30729](https://github.com/astral-sh/ruff/pull/30729))
- Speed up normalization of snippet text in diagnostic rendering ([#&#8203;30878](https://github.com/astral-sh/ruff/pull/30878))

##### CLI

- Include rule names in warning and error messages ([#&#8203;30575](https://github.com/astral-sh/ruff/pull/30575))

##### Documentation

- Add OpenGraph unfurl image to docs ([#&#8203;22839](https://github.com/astral-sh/ruff/pull/22839))
- Fix `PTH208` and `RUF056` documentation examples ([#&#8203;31039](https://github.com/astral-sh/ruff/pull/31039))
- Remove Markdown support instructions for `ruff-pre-commit` ([#&#8203;30979](https://github.com/astral-sh/ruff/pull/30979))
- \[`airflow`] Fix `AIR003` documentation example ([#&#8203;31624](https://github.com/astral-sh/ruff/pull/31624))
- \[`flake8-pyi`] Document fix safety for `docstring-in-stub` (`PYI021`) ([#&#8203;31374](https://github.com/astral-sh/ruff/pull/31374))
- \[`pylint`] Fix `PLR0912` documentation example ([#&#8203;31371](https://github.com/astral-sh/ruff/pull/31371))
- \[`pyupgrade`] Clarify `UP006` fix safety ([#&#8203;30843](https://github.com/astral-sh/ruff/pull/30843))
- \[`refurb`] Document fix safety for `delete-full-slice` (`FURB131`) ([#&#8203;31379](https://github.com/astral-sh/ruff/pull/31379))
- \[`refurb`] Document fix safety for `implicit-cwd` (`FURB177`) ([#&#8203;31380](https://github.com/astral-sh/ruff/pull/31380))
- \[`ruff`] Document fix safety for `unused-unpacked-variable` (`RUF059`) ([#&#8203;31382](https://github.com/astral-sh/ruff/pull/31382))
- \[`ruff`] Fix `RUF043` documentation example ([#&#8203;31199](https://github.com/astral-sh/ruff/pull/31199))
- \[`ruff`] Fix `RUF104` documentation example ([#&#8203;31375](https://github.com/astral-sh/ruff/pull/31375))
- \[`ruff`] Make examples error out-of-the-box (`RUF026`, `RUF032`, `RUF039`, `RUF041`, `RUF045`, `RUF055`, `RUF064`) ([#&#8203;30581](https://github.com/astral-sh/ruff/pull/30581))
- \[`pylint`] Note that `__hash__` is unsound for mutable classes (`PLW1641`) ([#&#8203;31264](https://github.com/astral-sh/ruff/pull/31264))
- Use dark colors for the rule legend in dark mode ([#&#8203;30754](https://github.com/astral-sh/ruff/pull/30754))

##### Contributors

- [@&#8203;MichaReiser](https://github.com/MichaReiser)
- [@&#8203;baltasarblanco](https://github.com/baltasarblanco)
- [@&#8203;shehryaur](https://github.com/shehryaur)
- [@&#8203;KainanP](https://github.com/KainanP)
- [@&#8203;AlexxRussell](https://github.com/AlexxRussell)
- [@&#8203;cheeto734](https://github.com/cheeto734)
- [@&#8203;chris-buckminster](https://github.com/chris-buckminster)
- [@&#8203;Aschenbath](https://github.com/Aschenbath)
- [@&#8203;charliermarsh](https://github.com/charliermarsh)
- [@&#8203;fixfon](https://github.com/fixfon)
- [@&#8203;MANOGNYA24](https://github.com/MANOGNYA24)
- [@&#8203;tamird](https://github.com/tamird)
- [@&#8203;SohamShrivastava](https://github.com/SohamShrivastava)
- [@&#8203;CYJienn](https://github.com/CYJienn)
- [@&#8203;vivodi](https://github.com/vivodi)
- [@&#8203;LUX-ETVERITAS](https://github.com/LUX-ETVERITAS)
- [@&#8203;sbc100](https://github.com/sbc100)
- [@&#8203;hector2394](https://github.com/hector2394)
- [@&#8203;cwkang1998](https://github.com/cwkang1998)
- [@&#8203;Yoruxyv](https://github.com/Yoruxyv)
- [@&#8203;DrSkyle](https://github.com/DrSkyle)
- [@&#8203;Wimpykid1a](https://github.com/Wimpykid1a)
- [@&#8203;dualfroz](https://github.com/dualfroz)
- [@&#8203;janosh](https://github.com/janosh)
- [@&#8203;ntBre](https://github.com/ntBre)

### [`v0.17.6`](https://github.com/astral-sh/ruff/blob/HEAD/CHANGELOG.md#0176)

[Compare Source](https://github.com/astral-sh/ruff/compare/0.17.5...0.17.6)

Released on 2026-11-19.

##### Preview features

- \[`flake8-type-checking`] Add a fix for `runtime-string-union` (`TC010`) ([#&#8203;15635](https://github.com/astral-sh/ruff/pull/15635))

##### Bug fixes

- Fix handling of parenthesized duplicate items (`B033`, `RUF068`) ([#&#8203;30493](https://github.com/astral-sh/ruff/pull/30493))
- \[`pyflakes`] Fix false negative when a name is assigned more than once (`F823`) ([#&#8203;30524](https://github.com/astral-sh/ruff/pull/30524))
- \[`pylint`] Avoid false positive when collection is modified in loop (`PLR1733`, `PLR1736`) ([#&#8203;30466](https://github.com/astral-sh/ruff/pull/30466))
- \[`ruff`] Avoid syntax error in `useless-finally` fix for inline `try` bodies (`RUF072`) ([#&#8203;30349](https://github.com/astral-sh/ruff/pull/30349))
- Treat relative imports from `.__future__` as ordinary imports ([#&#8203;30260](https://github.com/astral-sh/ruff/pull/30260))

##### Rule changes

- \[`flake8-simplify`] Avoid redundant `bool` wrappers in `SIM208` fixes ([#&#8203;30457](https://github.com/astral-sh/ruff/pull/30457))
- \[`pyflakes`] Ignore `__traceback_hide__` in `unused-variable` (`F841`) ([#&#8203;29600](https://github.com/astral-sh/ruff/pull/29600))

##### Performance

- Decode in-memory notebooks directly from their source string ([#&#8203;30385](https://github.com/astral-sh/ruff/pull/30385))
- Short-circuit exact qualified-name checks ([#&#8203;30058](https://github.com/astral-sh/ruff/pull/30058))
- Stream JSON diagnostics to the output writer ([#&#8203;30384](https://github.com/astral-sh/ruff/pull/30384))

##### Documentation

- Fix the multiline string example in Known Deviations from Black ([#&#8203;30447](https://github.com/astral-sh/ruff/pull/30447))
- Include the category in individual rule documentation pages ([#&#8203;30503](https://github.com/astral-sh/ruff/pull/30503))

##### Other changes

- Update Rust toolchain to 1.100 and MSRV to 1.98 ([#&#8203;30416](https://github.com/astral-sh/ruff/pull/30416))

##### Contributors

- [@&#8203;pseudo-usama](https://github.com/pseudo-usama)
- [@&#8203;G26karthik](https://github.com/G26karthik)
- [@&#8203;MichaReiser](https://github.com/MichaReiser)
- [@&#8203;apathydevil](https://github.com/apathydevil)
- [@&#8203;Shivansh-S17](https://github.com/Shivansh-S17)
- [@&#8203;charliermarsh](https://github.com/charliermarsh)
- [@&#8203;ntBre](https://github.com/ntBre)
- [@&#8203;anujdas](https://github.com/anujdas)
- [@&#8203;chammika](https://github.com/chammika)
- [@&#8203;imryanthedev](https://github.com/imryanthedev)
- [@&#8203;Daverball](https://github.com/Daverball)

</details>

---

### Configuration

📅 **Schedule**: (UTC)

- Branch creation
  - At any time (no schedule defined)
- Automerge
  - At any time (no schedule defined)

🚦 **Automerge**: Disabled by config. Please merge this manually once you are satisfied.

♻ **Rebasing**: Whenever PR is behind base branch, or you tick the rebase/retry checkbox.

🔕 **Ignore**: Close this PR and you won't be reminded about this update again.

---

 - [ ] <!-- rebase-check -->If you want to rebase/retry this PR, check this box

---

Refs #67: the standing issue for dependency updates, which the issue-link check requires every pull request to name.
<!--renovate-debug:eyJjcmVhdGVkSW5WZXIiOiI0NS40NC40IiwibGFiZWxzIjpbIm1lcmdlLXF1ZXVlIl0sInRhcmdldEJyYW5jaCI6Im1haW4iLCJ1cGRhdGVkSW5WZXIiOiI0NS40NC40In0=-->


## forgejo-actions, 2026-12-20T09:16:47-08:00

<!-- ai-review -->
**AI review** of `edb5606a92`: Clean Renovate patch bump of ruff 0.17.5→0.17.8 across two workflow files, properly annotated and referencing the standing dependency-update issue #67. No issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
