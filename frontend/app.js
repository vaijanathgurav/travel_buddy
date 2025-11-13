const API_BASE_URL =
  window.TRAVEL_BUDDY_API_BASE_URL ||
  document.querySelector('meta[name="api-base-url"]')?.content ||
  'http://localhost:8000/api';

const state = {
  token: sessionStorage.getItem('travelbuddy_token') || null,
  trips: [],
  groups: [],
  activeGroup: null,
};

const elements = {
  tripResults: document.querySelector('#trip-results'),
  filterForm: document.querySelector('#trip-filter-form'),
  destinationInput: document.querySelector('#filter-destination'),
  budgetInput: document.querySelector('#filter-budget'),
  groupList: document.querySelector('#group-list'),
  chatTitle: document.querySelector('#chat-title'),
  chatLog: document.querySelector('#chat-log'),
  chatForm: document.querySelector('#chat-form'),
  chatInput: document.querySelector('#chat-input'),
  navButtons: document.querySelectorAll('[data-view]'),
};

const SAMPLE_TRIPS = [
  {
    id: 'demo-1',
    title: 'Cherry Blossom Escape',
    destination: 'Tokyo, Japan',
    start_date: '2026-04-02',
    end_date: '2026-04-08',
    budget_max: 1500,
    interests: ['Cuisine', 'Culture'],
    owner_name: 'Sofia',
    description: 'Explore temples, take a day trip to Mt. Fuji, and visit TeamLab Borderless.',
  },
  {
    id: 'demo-2',
    title: 'Alpine Hiking Adventure',
    destination: 'Zermatt, Switzerland',
    start_date: '2026-07-12',
    end_date: '2026-07-20',
    budget_max: 2200,
    interests: ['Hiking', 'Photography'],
    owner_name: 'Arjun',
    description: 'Summit local peaks, capture sunrise vistas, and unwind at thermal spas.',
  },
];

const SAMPLE_GROUPS = [
  {
    id: 'group-1',
    name: 'Tokyo Foodies',
    members: 5,
    messages: [
      { sender: 'Sofia', content: 'Welcome everyone! Share must-try spots 🍣', created_at: '2025-11-12T08:05:00Z' },
      { sender: 'Leo', content: 'Ichiran ramen on arrival day?', created_at: '2025-11-12T08:10:00Z' },
    ],
  },
  {
    id: 'group-2',
    name: 'Swiss Trails',
    members: 4,
    messages: [
      { sender: 'Arjun', content: 'Packing list reminder: crampons optional?', created_at: '2025-11-10T18:45:00Z' },
      { sender: 'Mina', content: 'Weather looks sunny all week ☀️', created_at: '2025-11-11T09:12:00Z' },
    ],
  },
];

async function fetchJSON(url, options = {}) {
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };

  if (state.token) {
    headers.Authorization = `Bearer ${state.token}`;
  }

  try {
    const response = await fetch(url, { ...options, headers });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    return await response.json();
  } catch (error) {
    console.warn('[TravelBuddy] Falling back to sample data:', error.message);
    return null;
  }
}

async function loadTrips(params = {}) {
  const url = new URL(`${API_BASE_URL}/trips/`);
  Object.entries(params).forEach(([key, value]) => {
    if (value) url.searchParams.append(key, value);
  });

  const result = await fetchJSON(url.toString());
  state.trips = Array.isArray(result?.results) ? result.results : result ?? SAMPLE_TRIPS;
  renderTrips();
}

function renderTrips() {
  if (!state.trips.length) {
    elements.tripResults.innerHTML =
      '<p class="empty-state">No trips found. Post one to get started!</p>';
    return;
  }

  const html = state.trips
    .map(
      (trip) => `
      <article class="trip-card">
        <header>
          <div>
            <h3>${trip.title}</h3>
            <p class="muted">${trip.destination} • ${trip.start_date} → ${trip.end_date}</p>
          </div>
          <span class="badge">$${trip.budget_max ?? '—'} max</span>
        </header>
        <p>${trip.description ?? 'Plan details coming soon.'}</p>
        <footer class="trip-meta">
          <strong>Host:</strong> ${trip.owner_name ?? 'Anonymous'} ·
          <strong>Interests:</strong> ${(trip.interests || []).join(', ') || 'Flexible'}
        </footer>
      </article>
    `
    )
    .join('');

  elements.tripResults.innerHTML = html;
}

function renderGroups() {
  state.groups = SAMPLE_GROUPS;
  elements.groupList.innerHTML = state.groups
    .map(
      (group) => `
        <li>
          <button data-group="${group.id}">${group.name} <span class="badge">${group.members}</span></button>
        </li>
      `
    )
    .join('');
}

function attachGroupListeners() {
  elements.groupList.addEventListener('click', (event) => {
    if (event.target.matches('button[data-group]')) {
      const groupId = event.target.dataset.group;
      const group = state.groups.find((g) => g.id === groupId);
      if (!group) {
        return;
      }
      state.activeGroup = group;
      elements.chatTitle.textContent = group.name;
      elements.chatInput.disabled = false;
      elements.chatForm.querySelector('button[type="submit"]').disabled = false;
      elements.groupList.querySelectorAll('button').forEach((btn) =>
        btn.classList.toggle('active', btn.dataset.group === groupId)
      );
      renderChatMessages(group.messages);
    }
  });
}

function renderChatMessages(messages = []) {
  elements.chatLog.innerHTML = messages
    .map(
      (msg) => `
        <div class="chat-message">
          <span class="meta">${msg.sender} · ${new Date(msg.created_at).toLocaleString()}</span>
          <p>${msg.content}</p>
        </div>
      `
    )
    .join('');
  elements.chatLog.scrollTop = elements.chatLog.scrollHeight;
}

function attachChatForm() {
  elements.chatForm.addEventListener('submit', (event) => {
    event.preventDefault();
    const messageContent = elements.chatInput.value.trim();
    if (!messageContent || !state.activeGroup) {
      return;
    }

    const newMessage = {
      sender: 'You',
      content: messageContent,
      created_at: new Date().toISOString(),
    };
    state.activeGroup.messages.push(newMessage);
    renderChatMessages(state.activeGroup.messages);
    elements.chatInput.value = '';

    (async () => {
      await fetchJSON(`${API_BASE_URL}/messages/`, {
        method: 'POST',
        body: JSON.stringify({
          group: state.activeGroup.id,
          content: messageContent,
        }),
      });
    })();
  });
}

function attachFilters() {
  elements.filterForm.addEventListener('submit', (event) => {
    event.preventDefault();
    loadTrips({
      destination: elements.destinationInput.value,
      budget_max: elements.budgetInput.value,
    });
  });
}

function attachNavigation() {
  elements.navButtons.forEach((button) => {
    button.addEventListener('click', () => {
      const view = button.dataset.view;
      if (view === 'login') {
        alert('Traveler login flow coming soon.');
      } else if (view === 'register') {
        alert('Create your Travel Buddy account in the backend API.');
      } else if (view === 'post-trip') {
        window.scrollTo({ top: elements.tripResults.offsetTop, behavior: 'smooth' });
      } else if (view === 'discover') {
        window.scrollTo({ top: elements.tripResults.offsetTop, behavior: 'smooth' });
      }
    });
  });
}

function init() {
  loadTrips();
  renderGroups();
  attachGroupListeners();
  attachChatForm();
  attachFilters();
  attachNavigation();
}

document.addEventListener('DOMContentLoaded', init);

