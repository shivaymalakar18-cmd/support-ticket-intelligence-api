from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


# this function for valid Ticket
def test_valid_ticket():
    payload = {
        "ticket_id": "T101",
        "customer_name": "Rahul",
        "customer_email": "rahul@gmail.com",
        "channel": "email",
        "subject": "Payment issue",
        "message": "Mera paisa 2 baar cut gaya"
    }

    response = client.post("/analyze-ticket", json=payload)

    assert response.status_code == 200
    data = response.json()

    assert "category" in data
    assert "priority" in data
    assert "sentiment" in data


# Refund + Angry case
def test_refund_angry():
    payload = {
        "ticket_id": "T102",
        "customer_name": "Amit",
        "customer_email": "amit@gmail.com",
        "channel": "chat",
        "subject": "Refund",
        "message": "Give me refund now or I will go to court"
    }

    response = client.post("/analyze-ticket", json=payload)
    data = response.json()

    assert data["needs_human_review"] is True



# invalid input
def test_invalid_input():
    payload = {
        "ticket_id": "T103",
        "customer_name": "Raj"
    }

    response = client.post("/analyze-ticket", json=payload)

    assert response.status_code == 422


# Vague Ticket
def test_vague_ticket():
    payload = {
        "ticket_id": "T104",
        "customer_name": "Neha",
        "customer_email": "neha@gmail.com",
        "channel": "web",
        "subject": "Help",
        "message": "Issue"
    }

    response = client.post("/analyze-ticket", json=payload)
    data = response.json()

    assert data["needs_human_review"] is True

