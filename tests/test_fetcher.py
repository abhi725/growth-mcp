import pytest

from growth_mcp.core.fetcher import FetchError, _validate_url


@pytest.mark.parametrize(
    "url",
    [
        "http://127.0.0.1/",
        "http://localhost/admin",
        "http://10.0.0.8/internal",
        "http://192.168.1.1/router",
        "http://169.254.169.254/latest/meta-data",  # cloud metadata endpoint
        "ftp://example.com/file",
        "file:///etc/passwd",
    ],
)
def test_non_public_urls_rejected(url):
    with pytest.raises(FetchError):
        _validate_url(url)
