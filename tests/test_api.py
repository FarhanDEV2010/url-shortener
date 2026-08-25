from app.main import app


class TestCreateURL:
    def test_create_short_url(self, client):
        response = client.post("/api/urls", json={"target_url": "https://example.com"})
        assert response.status_code == 201
        body = response.json()
        assert len(body["key"]) == 6
        assert body["target_url"] == "https://example.com/"
        assert body["is_active"] is True

    def test_create_with_custom_key(self, client):
        response = client.post(
            "/api/urls",
            json={"target_url": "https://example.com", "custom_key": "my-link"},
        )
        assert response.status_code == 201
        assert response.json()["key"] == "my-link"

    def test_custom_key_conflict(self, client):
        payload = {"target_url": "https://example.com", "custom_key": "taken"}
        assert client.post("/api/urls", json=payload).status_code == 201
        assert client.post("/api/urls", json=payload).status_code == 409

    def test_invalid_custom_key_rejected(self, client):
        for bad in ["ab", "has space", "very" * 10, "bad!key"]:
            response = client.post(
                "/api/urls",
                json={"target_url": "https://example.com", "custom_key": bad},
            )
            assert response.status_code == 422, bad

    def test_invalid_target_url_rejected(self, client):
        response = client.post("/api/urls", json={"target_url": "not-a-url"})
        assert response.status_code == 422


class TestRedirect:
    def test_redirect_follows_key(self, client, created_url):
        response = client.get(f"/{created_url['key']}", follow_redirects=False)
        assert response.status_code == 307
        assert response.headers["location"].startswith("https://example.com")

    def test_unknown_key_returns_404(self, client):
        assert client.get("/nope123").status_code == 404

    def test_deactivated_key_returns_404(self, client, created_url):
        key = created_url["key"]
        assert client.delete(f"/api/urls/{key}").status_code == 204
        assert client.get(f"/{key}", follow_redirects=False).status_code == 404


class TestStats:
    def test_stats_after_clicks(self, client, created_url):
        key = created_url["key"]
        for _ in range(3):
            client.get(f"/{key}", follow_redirects=False)
        response = client.get(f"/api/stats/{key}")
        assert response.status_code == 200
        body = response.json()
        assert body["total_clicks"] >= 3
        assert body["unique_visitors"] >= 1
        assert body["last_click_at"] is not None

    def test_stats_unknown_key(self, client):
        assert client.get("/api/stats/missing").status_code == 404

    def test_unique_visitor_counting(self, client, created_url):
        key = created_url["key"]
        headers_a = {"user-agent": "browser-a"}
        headers_b = {"user-agent": "browser-b"}
        client.get(f"/{key}", headers=headers_a, follow_redirects=False)
        client.get(f"/{key}", headers=headers_b, follow_redirects=False)
        client.get(f"/{key}", headers=headers_a, follow_redirects=False)
        body = client.get(f"/api/stats/{key}").json()
        assert body["total_clicks"] == 3
        assert body["unique_visitors"] == 2


class TestMisc:
    def test_health(self, client):
        assert client.get("/health").json() == {"status": "ok"}

    def test_list_urls(self, client, created_url):
        response = client.get("/api/urls")
        assert response.status_code == 200
        keys = [item["key"] for item in response.json()]
        assert created_url["key"] in keys

class TestRateLimit:
    @staticmethod
    def _get_middleware():
        from app.middleware import RateLimitMiddleware
        stack = app.middleware_stack
        while stack is not None:
            if isinstance(stack, RateLimitMiddleware):
                return stack
            stack = getattr(stack, "app", None)

    def test_rate_limit_blocks_after_threshold(self, client, monkeypatch):
        from app.config import settings
        mw = self._get_middleware()
        mw.requests.clear()
        monkeypatch.setattr(settings, "rate_limit_requests", 3)
        monkeypatch.setattr(settings, "rate_limit_window_seconds", 60)
        statuses = [client.get("/health").status_code for _ in range(5)]
        assert statuses == [200, 200, 200, 429, 429]
        mw.requests.clear()
