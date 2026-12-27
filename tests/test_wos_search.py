import os
from unittest.mock import patch

import httpx

from acadsearch import AcademicSearchClient, PaperRecord


@patch.dict(os.environ, WOS_API_KEY="", CLARIVATE_API_KEY="")
def test_missing_wos_credentials_skip_request_and_warn_once() -> None:
    with patch("httpx.AsyncClient.get") as get:
        result = AcademicSearchClient().search_papers(
            "example", providers=["wos", "web_of_science", "clarivate", "clarivate_wos"]
        )
    get.assert_not_called()
    assert result.results == []
    assert result.providers_queried == []
    assert result.warnings == ["clarivate_wos: missing_credentials"]


@patch.dict(os.environ, WOS_API_KEY="", CLARIVATE_API_KEY="")
def test_skipped_wos_keeps_other_providers_results() -> None:
    paper = PaperRecord(id="example", title="Example")
    with patch("acadsearch.client.search_works_crossref", return_value=[paper]):
        result = AcademicSearchClient().search_papers(
            "example", providers=["crossref", "wos"], include_bibtex=False
        )
    assert result.results == [paper]
    assert result.providers_queried == ["crossref"]
    assert result.warnings == ["clarivate_wos: missing_credentials"]


@patch.dict(os.environ, WOS_API_KEY="", CLARIVATE_API_KEY="")
def test_authenticated_empty_wos_search_does_not_warn() -> None:
    client = AcademicSearchClient()
    # The provider also accepts keys set after client construction.
    os.environ["CLARIVATE_API_KEY"] = "test-key"
    with patch("httpx.AsyncClient.get", return_value=httpx.Response(200, json={"hits": []})) as get:
        result = client.search_papers("example", providers=["clarivate_wos"])
    get.assert_awaited_once()
    assert get.call_args.kwargs["headers"]["X-ApiKey"] == "test-key"
    assert result.results == []
    assert result.providers_queried == ["clarivate_wos"]
    assert result.warnings == []
