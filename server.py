from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import date, datetime
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
PUBLIC_DIR = ROOT / "public"
DB_PATH = DATA_DIR / "hotel_reservations.db"
SEED_PATH = DATA_DIR / "hotels.json"


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    with db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS hotels (
              id TEXT PRIMARY KEY,
              name TEXT NOT NULL,
              city TEXT NOT NULL,
              country TEXT NOT NULL,
              rating REAL NOT NULL,
              description TEXT NOT NULL,
              amenities TEXT NOT NULL,
              image TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS rooms (
              id TEXT PRIMARY KEY,
              hotel_id TEXT NOT NULL REFERENCES hotels(id),
              name TEXT NOT NULL,
              capacity INTEGER NOT NULL,
              beds TEXT NOT NULL,
              price INTEGER NOT NULL,
              total_rooms INTEGER NOT NULL,
              description TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS reservations (
              id TEXT PRIMARY KEY,
              room_id TEXT NOT NULL REFERENCES rooms(id),
              guest_name TEXT NOT NULL,
              email TEXT NOT NULL,
              check_in TEXT NOT NULL,
              check_out TEXT NOT NULL,
              guests INTEGER NOT NULL,
              created_at TEXT NOT NULL
            );
            """
        )

        hotel_count = conn.execute("SELECT COUNT(*) FROM hotels").fetchone()[0]
        if hotel_count:
            return

        seed = json.loads(SEED_PATH.read_text())
        for hotel in seed["hotels"]:
            conn.execute(
                """
                INSERT INTO hotels
                (id, name, city, country, rating, description, amenities, image)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    hotel["id"],
                    hotel["name"],
                    hotel["city"],
                    hotel["country"],
                    hotel["rating"],
                    hotel["description"],
                    json.dumps(hotel["amenities"]),
                    hotel["image"],
                ),
            )
        for room in seed["rooms"]:
            conn.execute(
                """
                INSERT INTO rooms
                (id, hotel_id, name, capacity, beds, price, total_rooms, description)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    room["id"],
                    room["hotel_id"],
                    room["name"],
                    room["capacity"],
                    room["beds"],
                    room["price"],
                    room["total_rooms"],
                    room["description"],
                ),
            )


def parse_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


def nights(check_in: str, check_out: str) -> int:
    return (parse_date(check_out) - parse_date(check_in)).days


def valid_stay(check_in: str, check_out: str) -> bool:
    try:
        return nights(check_in, check_out) > 0
    except ValueError:
        return False


def overlapping_reservations(conn: sqlite3.Connection, room_id: str, check_in: str, check_out: str) -> int:
    row = conn.execute(
        """
        SELECT COUNT(*) AS booked
        FROM reservations
        WHERE room_id = ?
          AND check_in < ?
          AND check_out > ?
        """,
        (room_id, check_out, check_in),
    ).fetchone()
    return int(row["booked"])


def room_available(conn: sqlite3.Connection, room_id: str, check_in: str, check_out: str) -> int:
    row = conn.execute("SELECT total_rooms FROM rooms WHERE id = ?", (room_id,)).fetchone()
    if not row:
        return 0
    return int(row["total_rooms"]) - overlapping_reservations(conn, room_id, check_in, check_out)


def hotel_payload(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "name": row["name"],
        "city": row["city"],
        "country": row["country"],
        "rating": row["rating"],
        "description": row["description"],
        "amenities": json.loads(row["amenities"]),
        "image": row["image"],
    }


def list_hotels(params: dict[str, list[str]]) -> dict[str, Any]:
    city = params.get("city", [""])[0].strip().lower()
    guests = int(params.get("guests", ["1"])[0] or "1")
    check_in = params.get("check_in", [""])[0]
    check_out = params.get("check_out", [""])[0]

    with db() as conn:
        hotels = [hotel_payload(row) for row in conn.execute("SELECT * FROM hotels ORDER BY rating DESC")]
        rooms = conn.execute(
            """
            SELECT rooms.*, hotels.name AS hotel_name
            FROM rooms
            JOIN hotels ON hotels.id = rooms.hotel_id
            WHERE rooms.capacity >= ?
            ORDER BY rooms.price ASC
            """,
            (guests,),
        ).fetchall()

        rooms_by_hotel: dict[str, list[dict[str, Any]]] = {}
        for room in rooms:
            available = room["total_rooms"]
            if check_in and check_out and valid_stay(check_in, check_out):
                available = room_available(conn, room["id"], check_in, check_out)
            if available <= 0:
                continue
            rooms_by_hotel.setdefault(room["hotel_id"], []).append(
                {
                    "id": room["id"],
                    "hotel_id": room["hotel_id"],
                    "name": room["name"],
                    "capacity": room["capacity"],
                    "beds": room["beds"],
                    "price": room["price"],
                    "available": available,
                    "description": room["description"],
                }
            )

    filtered = []
    for hotel in hotels:
        if city and city not in hotel["city"].lower():
            continue
        hotel_rooms = rooms_by_hotel.get(hotel["id"], [])
        if hotel_rooms:
            hotel["rooms"] = hotel_rooms
            hotel["from_price"] = min(room["price"] for room in hotel_rooms)
            filtered.append(hotel)

    return {"hotels": filtered}


def create_reservation(payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
    required = ["room_id", "guest_name", "email", "check_in", "check_out", "guests"]
    missing = [field for field in required if not payload.get(field)]
    if missing:
        return 400, {"error": f"Missing fields: {', '.join(missing)}"}

    check_in = str(payload["check_in"])
    check_out = str(payload["check_out"])
    if not valid_stay(check_in, check_out):
        return 400, {"error": "Check-out must be after check-in."}

    guests = int(payload["guests"])
    with db() as conn:
        room = conn.execute(
            """
            SELECT rooms.*, hotels.name AS hotel_name, hotels.city
            FROM rooms
            JOIN hotels ON hotels.id = rooms.hotel_id
            WHERE rooms.id = ?
            """,
            (payload["room_id"],),
        ).fetchone()
        if not room:
            return 404, {"error": "Room not found."}
        if guests > int(room["capacity"]):
            return 400, {"error": "This room does not fit the requested number of guests."}
        if room_available(conn, room["id"], check_in, check_out) <= 0:
            return 409, {"error": "That room is no longer available for the selected dates."}

        reservation_id = f"RES-{uuid.uuid4().hex[:8].upper()}"
        conn.execute(
            """
            INSERT INTO reservations
            (id, room_id, guest_name, email, check_in, check_out, guests, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                reservation_id,
                room["id"],
                str(payload["guest_name"]).strip(),
                str(payload["email"]).strip(),
                check_in,
                check_out,
                guests,
                datetime.utcnow().isoformat(timespec="seconds") + "Z",
            ),
        )

    total = int(room["price"]) * nights(check_in, check_out)
    return 201, {
        "reservation": {
            "id": reservation_id,
            "hotel": room["hotel_name"],
            "city": room["city"],
            "room": room["name"],
            "check_in": check_in,
            "check_out": check_out,
            "guests": guests,
            "total": total,
        }
    }


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/hotels":
            self.send_json(200, list_hotels(parse_qs(parsed.query)))
            return
        if parsed.path == "/api/reservations":
            with db() as conn:
                rows = conn.execute(
                    """
                    SELECT reservations.*, rooms.name AS room_name, hotels.name AS hotel_name
                    FROM reservations
                    JOIN rooms ON rooms.id = reservations.room_id
                    JOIN hotels ON hotels.id = rooms.hotel_id
                    ORDER BY created_at DESC
                    LIMIT 25
                    """
                ).fetchall()
            self.send_json(200, {"reservations": [dict(row) for row in rows]})
            return
        self.serve_static(parsed.path)

    def do_POST(self) -> None:
        if self.path != "/api/reservations":
            self.send_json(404, {"error": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            self.send_json(400, {"error": "Invalid JSON."})
            return
        status, response = create_reservation(payload)
        self.send_json(status, response)

    def serve_static(self, path: str) -> None:
        target = PUBLIC_DIR / ("index.html" if path in {"", "/"} else path.lstrip("/"))
        if not target.exists() or not target.is_file() or PUBLIC_DIR not in target.resolve().parents:
            self.send_json(404, {"error": "Not found"})
            return
        content_type = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "text/javascript; charset=utf-8",
        }.get(target.suffix, "application/octet-stream")
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(target.read_bytes())

    def send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    init_db()
    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    print("Hotel reservation app: http://127.0.0.1:8765")
    server.serve_forever()


if __name__ == "__main__":
    main()
