from app.resilience import DownstreamClient

def test_downstream_client_base_url():
    c = DownstreamClient(base_url="https://example.com")
    assert c.base_url.startswith("https://")
