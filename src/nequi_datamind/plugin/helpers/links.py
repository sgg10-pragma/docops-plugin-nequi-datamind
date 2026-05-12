from urllib.parse import parse_qsl, quote, urlencode, urlparse, urlunparse

from wikiops_sdk.domain import Document, NoteMessage, WarningMessage

from nequi_datamind.models import CreateDpCommand, NequiDataMindConfig


def resolve_documentation_target(
    config: NequiDataMindConfig,
    command: CreateDpCommand,
    tribe_doc: Document,
    child_title: str,
) -> tuple[str | None, list[NoteMessage], list[WarningMessage]]:
    """Resolve the documentation link target for a new data product entry.

    Resolution priority is:
    1) explicit ``command.documentation_path``,
    2) strategy-based derived path,
    3) remote URL rewrite fallback,
    4) derived path fallback with note.

    Args:
        config: Plugin configuration containing the default link strategy.
        command: Create command with optional explicit path and link strategy.
        tribe_doc: Parent tribe document used to derive child path and metadata.
        child_title: Child page title used to build the derived path.

    Returns:
        A tuple ``(target, notes, warnings)`` where ``target`` is the resolved
        documentation link (or ``None``), and notes/warnings explain the
        resolution path.

    Examples:
        >>> resolve_documentation_target(config=None, command=None, tribe_doc=None, child_title="dp-a")  # doctest: +SKIP
        ('/tribe/dp-a', [NoteMessage(...)], [])
    """
    if command.documentation_path:
        return command.documentation_path, [], []

    strategy = command.link_strategy or config.default_link_strategy
    child_path = derive_child_path(tribe_doc, child_title)

    if strategy == "explicit_path":
        return (
            None,
            [
                NoteMessage(
                    code="documentation_link_omitted",
                    message=(
                        "No explicit documentation path was provided, so the tribe inventory "
                        "link will remain empty."
                    ),
                )
            ],
            [],
        )

    if child_path is None:
        return (
            None,
            [],
            [
                WarningMessage(
                    code="missing_parent_path",
                    message=(
                        "The parent tribe reference does not expose locator.path, so the child "
                        "documentation link could not be derived."
                    ),
                )
            ],
        )

    if strategy == "derived_child_path":
        return (
            child_path,
            [
                NoteMessage(
                    code="documentation_link_derived_from_path",
                    message="The tribe inventory link will be derived from the child page path.",
                )
            ],
            [],
        )

    remote_url = tribe_doc.metadata.get("remote_url")
    if isinstance(remote_url, str) and remote_url:
        return (
            replace_page_path(remote_url, child_path),
            [
                NoteMessage(
                    code="documentation_link_derived_from_remote_url",
                    message=(
                        "The tribe inventory link will be derived from the parent page remote URL."
                    ),
                )
            ],
            [],
        )

    return (
        child_path,
        [
            NoteMessage(
                code="documentation_link_fell_back_to_path",
                message=(
                    "The parent page remote URL was unavailable, so the tribe inventory link "
                    "fell back to the derived child path."
                ),
            )
        ],
        [],
    )


def derive_child_path(parent_doc: Document, child_title: str) -> str | None:
    """Derive a child document path from a parent document path and title.

    Args:
        parent_doc: Parent document whose locator may include ``path``.
        child_title: Child page title appended to the parent path.

    Returns:
        A joined ``<parent_path>/<child_title>`` value when parent path exists;
        otherwise ``None``.

    Examples:
        >>> derive_child_path(parent_doc=None, child_title="dp-a")  # doctest: +SKIP
        '/tribe-a/dp-a'
    """
    path = parent_doc.ref.locator.get("path")
    if not path:
        return None
    return f"{path.rstrip('/')}/{child_title}"


def replace_page_path(remote_url: str, child_path: str) -> str:
    """Replace or append the ``pagePath`` query parameter in a remote URL.

    Existing query parameters are preserved, except any previous ``pagePath``
    value which is replaced with ``child_path``.

    Args:
        remote_url: Source URL that may include query parameters.
        child_path: New path value for the ``pagePath`` query parameter.

    Returns:
        A URL string with updated ``pagePath`` query parameter.

    Examples:
        >>> replace_page_path("https://example/wiki?pagePath=/old", "/new")
        'https://example/wiki?pagePath=/new'
    """
    parsed = urlparse(remote_url)
    query_items = [
        (key, value) for key, value in parse_qsl(parsed.query) if key != "pagePath"
    ]
    query_items.append(("pagePath", child_path))
    query = urlencode(query_items, doseq=True, quote_via=quote, safe="/")
    return urlunparse(parsed._replace(query=query))
