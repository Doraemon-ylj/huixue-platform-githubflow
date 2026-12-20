"""后端接口单元测试，使用 Flask 测试客户端，无需启动真实服务。"""
import pytest

from app import app


@pytest.fixture()
def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_health(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"
    assert resp.get_json()["version"] == "2.0.1"


def test_empty_score_report(client, monkeypatch):
    import app

    monkeypatch.setattr(app, "SCORE_RECORDS", [])
    resp = client.get("/api/reports/scores")
    body = resp.get_json()
    assert resp.status_code == 200
    assert body["student_count"] == 0
    assert body["average"] is None


def test_list_questions(client):
    resp = client.get("/api/questions")
    body = resp.get_json()
    assert resp.status_code == 200
    assert body["count"] >= 2


def test_search_questions(client):
    resp = client.get("/api/questions/search?keyword=配置")
    body = resp.get_json()
    assert resp.status_code == 200
    assert body["count"] >= 1
    assert "配置" in body["data"][0]["stem"]


def test_search_empty_keyword(client):
    resp = client.get("/api/questions/search?keyword=")
    assert resp.get_json()["count"] == 0


def test_get_question_not_found(client):
    resp = client.get("/api/questions/999")
    assert resp.status_code == 404


def test_create_question(client):
    resp = client.post("/api/questions", json={"stem": "测试题目", "type": "single"})
    assert resp.status_code == 201
    assert resp.get_json()["stem"] == "测试题目"


def test_delete_question(client):
    created = client.post(
        "/api/questions", json={"stem": "待删除题目"}
    ).get_json()
    resp = client.delete(f"/api/questions/{created['id']}")
    assert resp.status_code == 200
    assert resp.get_json()["deleted"]["id"] == created["id"]
    assert client.get(f"/api/questions/{created['id']}").status_code == 404


def test_delete_question_not_found(client):
    resp = client.delete("/api/questions/999")
    assert resp.status_code == 404


def test_judge_question(client):
    resp = client.get("/api/questions?type=judge")
    body = resp.get_json()
    assert resp.status_code == 200
    assert body["count"] >= 1
    assert body["data"][0]["type"] == "judge"


def test_score_report(client):
    resp = client.get("/api/reports/scores")
    body = resp.get_json()
    assert resp.status_code == 200
    assert body["average"] == 85.0
