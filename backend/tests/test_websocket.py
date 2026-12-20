
from fastapi.testclient import TestClient

from app.main import app
from app.services.websocket_manager import manager


client = TestClient(app)


def test_two_websocket_clients_and_connection_history():
    manager.active_connections.clear()
    manager.history.clear()
    manager.heartbeat_task = None

    with client.websocket_connect("/ws") as websocket1:
        first_event = websocket1.receive_json()

        assert first_event["event"] == "user_connected"
        assert first_event["online_count"] == 1
        assert "timestamp" in first_event

        with client.websocket_connect("/ws") as websocket2:
            # Klien pertama menerima pemberitahuan klien kedua.
            second_event_client1 = websocket1.receive_json()

            # Klien kedua menerima pemberitahuan koneksinya.
            second_event_client2 = websocket2.receive_json()

            assert second_event_client1["event"] == "user_connected"
            assert second_event_client2["event"] == "user_connected"
            assert second_event_client1["online_count"] == 2
            assert second_event_client2["online_count"] == 2

            status_response = client.get("/ws/status")

            assert status_response.status_code == 200
            assert status_response.json()["online_count"] == 2

        # Klien pertama menerima pemberitahuan klien kedua terputus.
        disconnect_event = websocket1.receive_json()

        assert disconnect_event["event"] == "user_disconnected"
        assert disconnect_event["online_count"] == 1

        status_response = client.get("/ws/status")

        assert status_response.status_code == 200
        assert status_response.json()["online_count"] == 1

    assert manager.get_online_count() == 0

    events = [item["event"] for item in manager.get_history()]

    assert events.count("user_connected") == 2
    assert events.count("user_disconnected") == 2
