const state = {
  selectedRoom: null,
};

const els = {
  city: document.querySelector("#city"),
  checkIn: document.querySelector("#checkIn"),
  checkOut: document.querySelector("#checkOut"),
  guests: document.querySelector("#guests"),
  searchButton: document.querySelector("#searchButton"),
  hotels: document.querySelector("#hotels"),
  resultCount: document.querySelector("#resultCount"),
  selectedRoom: document.querySelector("#selectedRoom"),
  bookingForm: document.querySelector("#bookingForm"),
  bookButton: document.querySelector("#bookButton"),
  roomId: document.querySelector("#roomId"),
  guestName: document.querySelector("#guestName"),
  email: document.querySelector("#email"),
  message: document.querySelector("#message"),
};

function isoDate(offsetDays) {
  const date = new Date();
  date.setDate(date.getDate() + offsetDays);
  return date.toISOString().slice(0, 10);
}

function setDefaults() {
  els.checkIn.value = isoDate(7);
  els.checkOut.value = isoDate(10);
}

function params() {
  return new URLSearchParams({
    city: els.city.value,
    check_in: els.checkIn.value,
    check_out: els.checkOut.value,
    guests: els.guests.value,
  });
}

function money(value) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(value);
}

function clearMessage() {
  els.message.textContent = "";
  els.message.classList.remove("error");
}

function showMessage(text, isError = false) {
  els.message.textContent = text;
  els.message.classList.toggle("error", isError);
}

function selectRoom(room, hotel) {
  state.selectedRoom = { ...room, hotelName: hotel.name };
  els.roomId.value = room.id;
  els.bookButton.disabled = false;
  els.selectedRoom.textContent = `${hotel.name} - ${room.name}, ${money(room.price)} per night`;
  clearMessage();
}

function roomMarkup(room, hotel) {
  return `
    <article class="room">
      <div>
        <h3>${room.name}</h3>
        <p>${room.description}</p>
        <small>${room.beds} · Fits ${room.capacity} · ${room.available} available</small>
      </div>
      <div>
        <div class="price">${money(room.price)}</div>
        <button data-room="${room.id}" type="button">Choose</button>
      </div>
    </article>
  `;
}

function hotelMarkup(hotel) {
  return `
    <article class="hotel-card">
      <img src="${hotel.image}" alt="${hotel.name}" />
      <div class="hotel-body">
        <div class="hotel-meta">
          <span>${hotel.city}, ${hotel.country}</span>
          <span>★ ${hotel.rating}</span>
          <span>from ${money(hotel.from_price)}</span>
        </div>
        <h2>${hotel.name}</h2>
        <p>${hotel.description}</p>
        <div class="amenities">
          ${hotel.amenities.map((item) => `<span>${item}</span>`).join("")}
        </div>
        <div class="room-list">
          ${hotel.rooms.map((room) => roomMarkup(room, hotel)).join("")}
        </div>
      </div>
    </article>
  `;
}

async function loadHotels() {
  clearMessage();
  els.hotels.innerHTML = '<div class="empty">Loading available stays...</div>';
  const response = await fetch(`/api/hotels?${params()}`);
  const data = await response.json();
  els.resultCount.textContent = `${data.hotels.length} match${data.hotels.length === 1 ? "" : "es"}`;

  if (!data.hotels.length) {
    els.hotels.innerHTML = '<div class="empty">No rooms match those filters. Try another city, date, or guest count.</div>';
    return;
  }

  els.hotels.innerHTML = data.hotels.map(hotelMarkup).join("");
  els.hotels.querySelectorAll("button[data-room]").forEach((button) => {
    button.addEventListener("click", () => {
      const hotel = data.hotels.find((candidate) =>
        candidate.rooms.some((room) => room.id === button.dataset.room)
      );
      const room = hotel.rooms.find((candidate) => candidate.id === button.dataset.room);
      selectRoom(room, hotel);
    });
  });
}

async function createReservation(event) {
  event.preventDefault();
  if (!state.selectedRoom) {
    showMessage("Choose a room first.", true);
    return;
  }

  const payload = {
    room_id: els.roomId.value,
    guest_name: els.guestName.value,
    email: els.email.value,
    check_in: els.checkIn.value,
    check_out: els.checkOut.value,
    guests: Number(els.guests.value),
  };

  els.bookButton.disabled = true;
  const response = await fetch("/api/reservations", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await response.json();
  els.bookButton.disabled = false;

  if (!response.ok) {
    showMessage(data.error || "Reservation failed.", true);
    return;
  }

  const reservation = data.reservation;
  showMessage(`Confirmed ${reservation.id}: ${reservation.room} at ${reservation.hotel}. Total ${money(reservation.total)}.`);
  state.selectedRoom = null;
  els.roomId.value = "";
  els.selectedRoom.textContent = "Choose a room to start.";
  els.bookButton.disabled = true;
  els.bookingForm.reset();
  await loadHotels();
}

els.searchButton.addEventListener("click", loadHotels);
els.bookingForm.addEventListener("submit", createReservation);
setDefaults();
loadHotels();
